# autodiff


## noise

```faust
 import("stdfaust.lib");
 process = no.noise;
```


## noop

```faust
import("stdfaust.lib");
process = _;
```


## ramp

```faust
process = 1e-3 : + ~ _ : %(2) : -(1);
```
