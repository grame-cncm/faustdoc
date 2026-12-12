# Frequently Asked Questions


## When to Use `int` or `float` Cast?

The [Signal Processor Semantics](https://faustdoc.grame.fr/manual/introduction/#signal-processor-semantic) section explains what a Faust program describes. In particular Faust considers two types of signals: *integer signals* and *floating point signals*. Mathematical operations either occur in the domain of integer numbers or in the domain of floating point numbers, depending on their types, read [here](https://faustdoc.grame.fr/manual/syntax/#numbers). Using explicit [int cast](https://faustdoc.grame.fr/manual/syntax/#int-primitive) or [float cast](https://faustdoc.grame.fr/manual/syntax/#float-primitive) may be needed to force a given computation to be done in the correct number domain.

Some language primitives (like [par](https://faustdoc.grame.fr/manual/syntax/#parallel-composition), [seq](https://faustdoc.grame.fr/manual/syntax/#sequential-composition), [route](https://faustdoc.grame.fr/manual/syntax/#route-primitive), [soundfile](https://faustdoc.grame.fr/manual/syntax/#soundfile-primitive), etc.) assume that their parameters are [Constant Numerical Expressions](https://faustdoc.grame.fr/manual/syntax/#constant-numerical-expressions) of the integer type. In this case the compiler automatically does *type promotion* and there is no need to use `int` cast to have the argument be of the integer type (note that an unneeded cast will simply be ignored and will not add unneeded computation in the generated code). 

User interface items produce *floating point signals*. Depending on their use later in the computed expression, using explicit `int` cast may also be needed to force a given computation to be done in the correct numerical domain.

## Does `select2` Behave Like a Standard C/C++ `if`?

The short answer is **no**, `select2` doesn't behave like the `if-then-else` of a traditional programming language, nor does `ba.if` of the standard library. To understand why, think of `select2` as the tuner of a radio: it selects what you listen to but does not prevent the various radio stations from broadcasting. Actually, `select2` could be easily redefined in Faust as:
   
```
select2(i, x, y) = (1-i) * x + i * y;
```

### Strict vs Lazy semantics

In computer science terminology, `select2(i,x,y)` has so-called *strict* semantics. This means that its three arguments `i`, `x`, `y` are always evaluated before `select2` itself is executed, even if `x` or `y` is not selected. The standard C/C++ `if-then-else` has *lazy* semantics. The *condition* is always executed, but depending on the value of the *condition*, only the *then* or the *else* branch is executed. 

The *strict* semantics of `select2` means that you cannot use it to prevent a division by zero in an expression, or the square root of a negative number, etc. For example, the following code will not prevent a division by zero error:
  
```
select2(x == 0, 1/x, 10000); 
```

You cannot use `ba.if` either because it is implemented using `select2` and has the same strict semantics. Therefore the following code will not prevent a division by zero error:
    
```
ba.if(x == 0, 10000, 1/x);
```

### But things are a little bit more complex...

Concerning the way `select2` is compiled by the Faust compiler, the strict semantics is always preserved. In particular, the type system flags problematic expressions and the stateful parts are always placed outside the `if`. For instance the DSP code:

```
process = button("choose"), (*(3) : +~_), (*(7):+~_) : select2;
```

is compiled as the following C++ code, where `fRec0[0]` and `fRec1[0]` contain the computation of each branch:

```c++
for (int i = 0; (i < count); i = (i + 1)) {
    fRec0[0] = (fRec0[1] + (3.0f * float(input0[i])));
    fRec1[0] = (fRec1[1] + (7.0f * float(input1[i])));
    output0[i] = FAUSTFLOAT((iSlow0 ? fRec1[0] : fRec0[0]));
    fRec0[1] = fRec0[0];
    fRec1[1] = fRec1[0];
}
```

For code optimization strategies, the generated code is not *fully* strict on `select2`. When Faust produces C++ code, the C++ compiler can decide to *avoid the execution of the stateless part of the signal that is not selected* (and not needed elsewhere). This doesn't change the semantics of the output signal, but it changes the strictness of the code if a division by zero would have been executed in the stateless part. When stateless expressions are used, they are by default generated using a *non-strict* conditional expression. 

For instance the following DSP code:

```
process = select2((+(1)~_)%10, sin:cos:sin:cos, cos:sin:cos:sin);
```

is compiled in C/C++ as:

```c++
for (int i0 = 0; i0 < count; i0 = i0 + 1) {
    iRec0[0] = iRec0[1] + 1;
    output0[i0] = FAUSTFLOAT(((iRec0[0] % 10) 
        ? std::sin(std::cos(std::sin(std::cos(float(input1[i0]))))) 
        : std::cos(std::sin(std::cos(std::sin(float(input0[i0])))))));
    iRec0[1] = iRec0[0];
}
```

where only one of the *then* or *else* branch will be effectively computed, thus saving CPU. 

If computing both branches is really desired, the `-sts (--strict-select)` option can be used to force their computation by putting them in local variables, as shown in the following *generated with `-sts`* code version of the same DSP code:

```c++
for (int i0 = 0; i0 < count; i0 = i0 + 1) {
    iRec0[0] = iRec0[1] + 1;
    float fThen0 = std::cos(std::sin(std::cos(std::sin(float(input0[i0])))));
    float fElse0 = std::sin(std::cos(std::sin(std::cos(float(input1[i0])))));
    output0[i0] = FAUSTFLOAT(((iRec0[0] % 10) ? fElse0 : fThen0));
    iRec0[1] = iRec0[0];
}
```

to therefore preserve the strict semantic, even if a non-strict `(cond) ? then : else` form is used to produce the result of the `select2` expression. 

This can be helpful for [debugging purposes](https://faustdoc.grame.fr/manual/debugging/#debugging-at-runtime) like testing if there is no division by 0, or producing `INF` or `NaN` values. The [interp-tracer](https://github.com/grame-cncm/faust/tree/master-dev/tools/benchmark#interp-tracer) can be used for that by adding  the `-sts` option.

So again remember that `select2` cannot be used to **avoid computing something**. For computations that need to avoid some values or ranges (like doing  `val/0` that would return `INF`, or `log` of a negative value that would return `NaN`), the solution is to use  `min` and  `max` to force the arguments to be in the correct domain of values. For example, to avoid division by 0, you can write `1/max(ma.EPSILON, x)`. 

Note that `select2` is also typically used to compute `rdtable`/`rwtable` access indexes. In this case, computing an *out-of-bounds* array index is not a problem if it is not used later.

## What properties does the Faust compiler and generated code have ? [WIP]

### Compiler

The compiler itself is [turing complete](https://en.wikipedia.org/wiki/Turing_completeness) because it contains a pattern matching meta-programming model. Thus a Faust DSP program can loop at compile time. For instance the following:

```
foo = foo;
process = foo;
```

will loop and hopefully end with the message: *ERROR : after 400 evaluation steps, the compiler has detected an endless evaluation cycle of 2 steps* because the compiler contains an infinite loop detection heuristic.

### Generated code

The generated code computes the sample in a *finite number* of operations, thus a DSP program that would loop infinitely cannot be written. It means the generated code is not turing complete. This is of course a limitation because certain classes of algorithms cannot be expressed (**TODO**: Newton approximation used in diode VA model). But on the contrary it gives a strong garanty on the upper bound of CPU cost that is quite interesting to have when deploying a program in a real-time audio context.

### Memory footprint

The DSP memory footprint is perfectly known at compile time, so the generated code always consume a finite amount of memory. Moreover the standard deployement model is to allocate the DSP a load time, init it with a given sample-rate, then execute the DSP code, be repeatedly calling the `compute` function to process audio buffers.

### CPU footprint  

Since the generated code computes the sample in a *finite number* of operations, CPU use has an upper bound, which is a helpful property when deploying a program in a real-time audio context. Read [Does `select2` Behave Like a Standard C/C++ `if`?](#does-select2-behave-like-a-standard-cc-if) for some subtle issues concerning the `select2` primitive.


## Pattern matching and lists

Strictly speaking, there are no lists in Faust. For example the expression `()` or `NIL` in Lisp, which indicates an empty list, does not exist in Faust. Similarly, the distinction in Lisp between the number `3` and the list with only one element `(3)` does not exist in Faust. 

However, list operations can be simulated (in part) using the parallel binary composition operation `,` and pattern matching. The parallel composition operation is right-associative. This means that the expression `(1,2,3,4)` is just a simplified form of the fully parenthesized expression `(1,(2,(3,4)))`. The same is true for `(1,2,(3,4))` which is also a simplified form of the same fully parenthesized expression `(1,(2,(3,4)))`. 

You can think of pattern-matching as always being done on fully parenthesized expressions. Therefore no Faust function can ever distinguish `(1,2,3,4)` from `(1,2,(3,4))`, because they represent the same fully parenthesized expression `(1,(2,(3,4)))`. 

This is why `ba.count( ((1,2), (3,4), (5,6)) )` is not 3 but 4, and also why `ba.count( ((1,2), ((3,4),5,6)) )` is not 2 but 4. 

Explanation: in both cases the fully parenthesized expression is `( (1,2),((3,4),(5,6)) )`. The definition of  `ba.count ` being:

```
count((x,y)) = 1 + count(y);  // rule R1
count(x)     = 1;             // rule R2 
```
we have:

```
ba.count( ((1,2),((3,4),(5,6))) ) 
-R1->   1 + ba.count( ((3,4),(5,6)) ) 
-R1->   1 + 1 +  ba.count( (5,6) ) 
-R1->   1 + 1 + 1 + ba.count( 6 )
-R2->   1 + 1 + 1 + 1 
```
Please note that pattern matching is not limited to parallel composition, the other composition operators `(<: : :> ~)` can be used too.

## What is the situation about Faust compiler licence and the deployed code?

*Question: Does the Faust compiler license (LGPL) apply somehow to the code exports that it produces as well? Or can the license of the exported code be freely chosen such that one could develop proprietary software (e.g. VST plugins) using Faust?*

Answer: You can freely use Faust to develop proprietary software. The LGPL license of the compiler *doesn't* apply to the code generated by the compiler. 

The license of the code generated by the Faust compiler depends only on the licenses of the input files. You should therefore check the licenses of the Faust libraries used and the architecture files. On the whole, when used unmodified, Faust libraries and architecture files are compatible with proprietary, non-open source use.


## Pathnames in the GUI items

Compiling the following code:

```
import("stdfaust.lib");
nBands = 8;
filterBank(N) = hgroup("Filter Bank",seq(i,N,oneBand(i)))
with {
    oneBand(j) = vgroup("Band",fi.peak_eq(l,f,b))
    with {
        a = j+1; // just so that band numbers don't start at 0
        l = vslider("[2]Level[unit:db]",0,-70,12,0.01) : si.smoo;
        f = nentry("[1]Freq",(80+(1000*8/N*(j+1)-80)),20,20000,0.01) : si.smoo;
        b = f/hslider("[0]Q[style:knob]",1,1,50,0.01) : si.smoo;
    };
};
process = filterBank(nBands);
```

gives the `ERROR : path '/Filter_Bank/Band/Q' is already used` message. This is because we typically want to distinguish pathnames to be controlled by OSC messages for instance. So a proper solution would be to rewrite the code with:

```
import("stdfaust.lib");
nBands = 8;
filterBank(N) = hgroup("Filter Bank",seq(i,N,oneBand(i)))
with {
    oneBand(j) = vgroup("Band %a",fi.peak_eq(l,f,b))
    with {
        a = j+1; // just so that band numbers don't start at 0
        l = vslider("[2]Level[unit:db]",0,-70,12,0.01) : si.smoo;
        f = nentry("[1]Freq",(80+(1000*8/N*(j+1)-80)),20,20000,0.01) : si.smoo;
        b = f/hslider("[0]Q[style:knob]",1,1,50,0.01) : si.smoo;
    };
};
process = filterBank(nBands);
```

to produce this GUI:

<p><img src="pathname.png" class="mx-auto d-block" width="50%">
<center><em>Distinct GUI items to have different pathnames</em></center> </p>

The rules are the following:

- Two input controls cannot share the same path (ERROR)
- An input control and a bargraph cannot have the same path (ERROR)
- Two bargraphs can have the same path ([WARNING](https://faustdoc.grame.fr/manual/errors/#warning-messages))

## Surprising effects of vgroup/hgroup on how controls and parameters work

User interface widget primitives like `button`, `vslider/hslider`, `vbargraph/hbargraph` allow for an abstract description of a user interface from within the Faust code. They can be grouped in a hierarchical manner using `vgroup/hgroup/tgroup` primitives. Each widget then has an associated path name obtained by concatenating the labels of all its surrounding groups with its own label.

Widgets that have the **same path** in the hierarchical structure will correspond to a same controller and will appear once in the GUI. For instance the following DSP code does not contain any explicit grouping mechanism:

```
import("stdfaust.lib");

freq1 = hslider("Freq1", 500, 200, 2000, 0.01);
freq2 = hslider("Freq2", 500, 200, 2000, 0.01);

process = os.osc(freq1) + os.square(freq2), os.osc(freq1) + os.triangle(freq2);
```
<p><img src="group1.png" class="mx-auto d-block" width="50%">
<center><em>Shared freq1 and freq2 controllers</em></center> </p>

So even if  `freq1` and  `freq2` controllers are used as parameters at four different places, `freq1` used in `os.osc(freq1)` and `os.square(freq1)` will have the same path (like `/foo/Freq1`), be associated with a unique controller, and will finally appear once in the GUI. The same mechanism applies to `freq2`.

Now if some grouping mechanism is used to better control the UI rendering, as in the following DSP code: 

```
import("stdfaust.lib");

freq1 = hslider("Freq1", 500, 200, 2000, 0.01);
freq2 = hslider("Freq2", 500, 200, 2000, 0.01);

process = hgroup("Voice1", os.osc(freq1) + os.square(freq2)), hgroup("Voice2", os.osc(freq1) + os.triangle(freq2));
```

The `freq1` and  `freq2` controllers now don't have the same path in each group (like `/foo/Voice1/Freq1` and `/foo/Voice1/Freq2` in the first group, and `/foo/Voice2/Freq1` and `/foo/Voice2/Freq2` in the second group), and so four separate controllers and UI items are finally created. 

<p><img src="group2.png" class="mx-auto d-block" width="60%">
<center><em>Four freq1 and freq2 controllers</em></center> </p>

Using the relative pathname as explained in [Labels as Pathnames](https://faustdoc.grame.fr/manual/syntax/#labels-as-pathnames) possibly allows us to move `freq1` one level higher in the hierarchical structure, thus having again a unique path (like `/foo/Freq1`) and controller: 

```
import("stdfaust.lib");

freq1 = hslider("../Freq1", 500, 200, 2000, 0.01);
freq2 = hslider("Freq2", 500, 200, 2000, 0.01);

process = hgroup("Voice1", os.osc(freq1) + os.square(freq2)), hgroup("Voice2", os.osc(freq1) + os.triangle(freq2));
```

<p><img src="group3.png" class="mx-auto d-block" width="40%">
<center><em>freq1 moved one step higher in the hierarchical structure</em></center> </p>

Note that the name for a given `hgroup`, `vgroup`, or `tgroup` can be used more than once, and they will be merged. This can be useful when you want to define different names for different widget signals, but still want to group them. For example, this pattern can be used to separate a synth's UI design from the implementation of the synth's DSP:

```
import("stdfaust.lib");

synth(foo, bar, baz) = os.osc(foo+bar+baz);

synth_ui = synth(foo, bar, baz)
with {
    ui(x) = hgroup("Synth", x);
    leftcol(x) = ui(vgroup("[0]foobar", x));
    foo = leftcol(hslider("[0]foo", 100, 20, 1000, 1));
    bar = leftcol(hslider("[1]bar", 100, 20, 1000, 1));
    baz = ui(vslider("[1]baz", 100, 20, 1000, 1));
};

process = synth_ui;
```

<p><img src="group4.png" class="mx-auto d-block" width="40%">
<center><em>naming and grouping</em></center> </p>

## What Are the Rules Used for Partial Application?

Assuming `F` is not an abstraction and has `n+m` inputs and `A` has `n` outputs, then we have the rewriting rule `F(A) ==> A,bus(m):F (with bus(1) = _ and bus(n+1) = _,bus(n))`

There is an exception when `F` is a binary operation like `+,-,/,*`. In this case, the rewriting rule is `/(3) ==> _,3:/`. In other words, when we apply only one argument, it is the second one.


## Control Rate Versus Audio Rate

Question: *I have a question about sample-rate/control-rate issues. I have a Faust code that takes channel pressure messages from my keyboard as input, therefore at control rate, and outputs an expression signal at sample rate. The first part of the code can run at control rate, but I want to force it to run at sample rate (otherwise unwanted behavior will appear). Is there a simple way of forcing my pressure signal to be at sample rate (without applying smoothing, which may also result in unwanted behavior)?*

Answer: The [ba.kr2ar](https://faustlibraries.grame.fr/libs/basics/#bakr2ar) function can be used for that purpose.

## Displaying labels with numbers

Question: *Is there a way to force the sliders to show in numerical order respecting tens?* 
 
Answer: Labels can contain variable parts. These are indicated with the sign % followed by the name of a variable. For a detailed explanation of how to use this feature, refer to the [comprehensive documentation](https://faustdoc.grame.fr/manual/syntax/#variable-parts-of-a-label).

## Semantics of Bargraphs

Question: *When are control-rate outputs (like hbargraph/vbargraph) calculated every sample?* 

Answer: This depends on the nature of the signal entering the bargraph. If it's a control-rate signal, as in `process = vslider("foo", 0, 0, 1, 0.01) : vbargraph("bar", 0, 1);`, then updating is done at control rate:

```C++
virtual void compute(int count, FAUSTFLOAT** inputs, FAUSTFLOAT** outputs)
{
    FAUSTFLOAT* output0 = outputs[0];
    fVbargraph0 = FAUSTFLOAT(float(fVslider0));
    float fSlow0 = fVbargraph0;
    for (int i0 = 0; i0 < count; i0 = i0 + 1) {
        output0[i0] = FAUSTFLOAT(fSlow0);
    }
}
```

But if the signal is at sample rate, as in `process = vslider("foo", 0, 0, 1, 0.01) : si.smooth(0.9) : vbargraph("bar", 0, 1);`, the calculation must be at sample rate to be correct (that is, to properly update the signal state at each sample), even if all the values are not displayed:

```C++
virtual void compute(int count, FAUSTFLOAT** inputs, FAUSTFLOAT** outputs) 
{
    FAUSTFLOAT* output0 = outputs[0];
    float fSlow0 = fConst0 * float(fVslider0);
    for (int i0 = 0; i0 < count; i0 = i0 + 1) {
        fRec0[0] = fSlow0 + fConst1 * fRec0[1];
        fVbargraph0 = FAUSTFLOAT(fRec0[0]);
        output0[i0] = FAUSTFLOAT(fVbargraph0);
        fRec0[1] = fRec0[0];
    }
}
```
