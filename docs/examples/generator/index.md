# generator


## brightOrgan

```faust
import("stdfaust.lib");

declare name "brightOrgan";
declare author "Claude AI";

// Safe frequency limit (well below Nyquist)
MAX_FREQ = ma.SR/2-1000;

// Safe filter function - clamps frequency to safe range
safe_resonlp(f, q, gain) = fi.resonlp(min(f, MAX_FREQ*0.4), q, gain);
safe_lowpass(order, f) = fi.lowpass(order, max(20, min(f, MAX_FREQ*0.9)));

// Organ parameters
freq = hslider("h:Main/freq [style:knob][midi:ctrl 1]", 220, 55, 880, 0.1);
gate = button("h:Main/gate [midi:ctrl 64]");
volume = hslider("h:Main/volume [style:knob][midi:ctrl 7]", 0.5, 0, 1, 0.01);

// Organ stops
foundation8 = hslider("h:Stops/Foundation 8' [style:knob][midi:ctrl 14]", 0.8, 0, 1, 0.01);
principal4 = hslider("h:Stops/Principal 4' [style:knob][midi:ctrl 15]", 0.5, 0, 1, 0.01);
fifteenth2 = hslider("h:Stops/Fifteenth 2' [style:knob][midi:ctrl 16]", 0.3, 0, 1, 0.01);
flute8 = hslider("h:Stops/Flute 8' [style:knob][midi:ctrl 17]", 0.4, 0, 1, 0.01);
nasard = hslider("h:Stops/Nasard 2 2/3' [style:knob][midi:ctrl 18]", 0.2, 0, 1, 0.01);
tierce = hslider("h:Stops/Tierce 1 3/5' [style:knob][midi:ctrl 19]", 0.15, 0, 1, 0.01);

// Reverb parameters
reverbAmount = hslider("h:Reverb/Amount [style:knob][midi:ctrl 91]", 0.3, 0, 1, 0.01);
reverbDamp = hslider("h:Reverb/Damp [style:knob][midi:ctrl 92]", 0.5, 0, 1, 0.01);
reverbSize = hslider("h:Reverb/Size [style:knob][midi:ctrl 93]", 0.6, 0, 1, 0.01);

// Organ pipe generator (filtered square wave + breath noise)
organ_pipe(f, brightness) = pipe
    with {
        // Clamp frequency to safe range
        safe_f = min(f, MAX_FREQ);

        // Square wave with odd harmonics
        square = os.square(safe_f);

        // Low-pass filter to soften the sound
        cutoff = safe_f*(2+brightness*8);
        filtered = square:safe_lowpass(2, cutoff);

        // Characteristic organ breath noise (with safe filter)
        breath = no.noise*0.015:safe_resonlp(safe_f, 1, 1);

        pipe = filtered+breath;
    };

// Flute pipe (more sinusoidal)
flute_pipe(f) = pipe
    with {
        // Clamp frequency to safe range
        safe_f = min(f, MAX_FREQ);

        // Dominant sinusoidal fundamental
        fundamental = os.osc(safe_f);
        // Some harmonics (only if frequency allows)
        h2 = os.osc(min(safe_f*2, MAX_FREQ))*0.25*(safe_f*2<MAX_FREQ);
        h3 = os.osc(min(safe_f*3, MAX_FREQ))*0.08*(safe_f*3<MAX_FREQ);
        // Flute breath noise (with safe filter)
        breath = no.noise*0.02:safe_resonlp(safe_f*1.5, 2, 1);

        pipe = fundamental+h2+h3+breath;
    };

// Combined stops
organ = (// Foundation 8' (fundamental)
organ_pipe(freq, 0.3)*foundation8+

// Principal 4' (upper octave)
organ_pipe(freq*2, 0.4)*principal4+

// Fifteenth 2' (two octaves)
organ_pipe(freq*4, 0.5)*fifteenth2+

// Flute 8'
flute_pipe(freq)*flute8+

// Nasard 2 2/3' (perfect fifth)
flute_pipe(freq*3)*nasard*0.7+

// Tierce 1 3/5' (major third)
flute_pipe(freq*5)*tierce*0.5)/4;

// Organ envelope (characteristic slow attack)
env = en.asr(0.1, 1, 0.2, gate);

// Dry signal
dry = organ*env*volume;

// Smaller reverb with adjustable parameters
reverb(x) = x:re.mono_freeverb(reverbSize, reverbDamp, 0.3, 6000);

// Dry/wet mix
output = dry*(1-reverbAmount*0.5)+reverb(dry)*reverbAmount;

// Stereo output
process = output<:_, _;
```


## churchOrgan

```faust
declare name "churchOrgan";
declare author "Remi Chapelle";

import("stdfaust.lib");

// GUI
f = hslider("[00]freq[unit:Hz]", 440, 50, 1000, 0.1);
g = hslider("[01]gain", 1, 0, 1, 0.01);
t = button("[10]gate"):si.smoo;
p8 = hslider("[03]gain 8ve partial", 1, 0, 1, 0.01);
p5 = hslider("[04]gain 5th partial", 1, 0, 1, 0.01);
p3 = hslider("[05]gain 3d partial", 1, 0, 1, 0.01);
px = hslider("[06]gain other partials", 0.05, 0, 1, 0.01);
p0 = hslider("[02]gain fundamental", 1, 0, 1, 0.01);
psub = hslider("[07]gain lower octave", 1, 0, 1, 0.01);
nog = hslider("[08]noise gain", 0.01, 0, 1, 0.001);
pg = hslider("[09]gain preset", 1, 0, 1, 0.01);

// Reverb
r = dm.zita_light;

// Instrument
orgue = os.osc(f)*p0+os.osc(f*2)*p8+os.osc(f*0.5)*psub*0.5+os.osc(f*1.5)*p5*0.3+os.osc(f*3)*p5*0.9+os.osc(f*4)*p8*0.8+os.osc(f*5)*p3*0.7+os.osc(f*6)*p5*0.6+os.osc(f*7)*px*0.5+os.osc(f*8)*p8*0.6+os.osc(f*9)*px*0.3+os.osc(f*10)*p3*0.2+os.osc(f*11)*px*0.15+os.osc(f*12)*p5*0.1+os.osc(f*13)*px*0.8+os.osc(f*14)*px*0.6+os.osc(f*15)*px*0.5+os.osc(f*16)*p8*0.4+no.noise*nog;

process = orgue*g*t<:r;
```


## dx7

```faust
//-----------------------------------
//  Examples of the DX7 library
//  From algorithm 1 to 32
//-----------------------------------

import("stdfaust.lib");

process = dx.algorithm(1)<:_, _;
```


## filterOsc

```faust
declare name "filterOSC";
declare version "0.0";
declare author "JOS, revised by RM";
declare description "Simple application demoing filter based oscillators.";

import("stdfaust.lib");

process = dm.oscrs_demo;
```


## noise

```faust
// WARNING: This is a "legacy example based on a deprecated library". Check noises.lib
// for more accurate examples of noise functions

declare name 		"Noise";
declare version 	"1.1";
declare author 		"Grame";
declare license 	"BSD";
declare copyright 	"(c)GRAME 2009";

//-----------------------------------------------------------------
// Noise generator and demo file for the Faust math documentation
//-----------------------------------------------------------------
<mdoc>
\section{Presentation of the "noise.dsp" Faust program}
This program describes a white noise generator with an interactive volume, using a random function.

\subsection{The random function}
The \texttt{random} function describes a generator of random numbers, which equation follows. You should notice hereby the use of an integer arithmetic on 32 bits, relying on integer wrapping for big numbers.
<equation>random</equation>

\subsection{The noise function}
The white noise then corresponds to:
<equation>noise</equation>
</mdoc>

random = +(12345)~*(1103515245);
noise = random/2147483647.0;
<mdoc>
\subsection{Just add a user interface element to play volume!}
Finally, the sound level of this program is controlled by a user slider, which gives the following equation:
<equation>process</equation>
</mdoc><mdoc>
\section{Block-diagram schema of process}
This process is illustrated on figure 1.
<diagram>process</diagram>
</mdoc>

process = noise*vslider("Volume[style:knob][acc: 0 0 -10 0 10]", 0.5, 0, 1, 0.1);
<mdoc>
\section{Notice of this documentation}
You might be careful of certain information and naming conventions used in this documentation:
<notice/>

\section{Listing of the input code}
The following listing shows the input Faust code, parsed to compile this mathematical documentation.
<listing/>
</mdoc>
```


## noiseMetadata

```faust
// WARNING: This is a "legacy example based on a deprecated library". Check noises.lib
// for more accurate examples of noise functions
<mdoc>
\title{<metadata>name</metadata>}
\author{<metadata>author</metadata>}
\date{\today}
\maketitle

\begin{tabular}{ll}
	\hline
	\textbf{name}		& <metadata>name</metadata> \\
	\textbf{version} 	& <metadata>version</metadata> \\
	\textbf{author} 	& <metadata>author</metadata> \\
	\textbf{license} 	& <metadata>license</metadata> \\
	\textbf{copyright} 	& <metadata>copyright</metadata> \\
	\hline
\end{tabular}
\bigskip
</mdoc>//-----------------------------------------------------------------
// Noise generator and demo file for the Faust math documentation
//-----------------------------------------------------------------

declare name 		"noiseMetadata";
// avoid same name as in noise.dsp
declare version 	"1.1";
declare author 		"Grame";
declare author 		"Yghe";
declare license 	"BSD";
declare copyright 	"(c)GRAME 2009";
<mdoc>
\section{Presentation of the "noise.dsp" Faust program}
This program describes a white noise generator with an interactive volume, using a random function.

\subsection{The random function}
</mdoc>

random = +(12345)~*(1103515245);
<mdoc>
The \texttt{random} function describes a generator of random numbers, which equation follows. You should notice hereby the use of an integer arithmetic on 32 bits, relying on integer wrapping for big numbers.
<equation>random</equation>

\subsection{The noise function}
</mdoc>

noise = random/2147483647.0;
<mdoc>
The white noise then corresponds to:
<equation>noise</equation>

\subsection{Just add a user interface element to play volume!}
</mdoc>

process = noise*vslider("Volume[style:knob]", 0, 0, 1, 0.1);
<mdoc>
Finally, the sound level of this program is controlled by a user slider, which gives the following equation:
<equation>process</equation>

\section{Block-diagram schema of process}
This process is illustrated on figure 1.
<diagram>process</diagram>

\section{Notice of this documentation}
You might be careful of certain information and naming conventions used in this documentation:
<notice />

\section{Listing of the input code}
The following listing shows the input Faust code, parsed to compile this mathematical documentation.
<listing mdoctags="false" dependencies="false" distributed="false" />
</mdoc>
```


## osc

```faust
declare name 		"osc";
declare version 	"1.0";
declare author 		"Grame";
declare license 	"BSD";
declare copyright 	"(c)GRAME 2009";

//-----------------------------------------------
// 		Sinusoidal Oscillator
//-----------------------------------------------

import("stdfaust.lib");

vol = hslider("volume [unit:dB]", 0, -96, 0, 0.1):ba.db2linear:si.smoo;
freq = hslider("freq [unit:Hz]", 1000, 20, 24000, 1);

process = vgroup("Oscillator", os.osc(freq)*vol);
```


## osci

```faust
declare name 		"osci";
declare version 	"1.0";
declare author 		"Grame";
declare license 	"BSD";
declare copyright 	"(c)GRAME 2009";

//-----------------------------------------------
// 		  Sinusoidal Oscillator
//		(with linear interpolation)
//-----------------------------------------------

import("stdfaust.lib");

vol = hslider("volume [unit:dB]", 0, -96, 0, 0.1):ba.db2linear:si.smoo;
freq = hslider("freq [unit:Hz]", 1000, 20, 24000, 1);

process = vgroup("Oscillator", os.osci(freq)*vol);
```


## oteyPianoV1

```faust
declare name "OteyPiano";
declare author "Faust port of C. Otey's piano model (Stanford Ph210, 2007) by Claude Fable AI";
declare reference "http://large.stanford.edu/courses/2007/ph210/otey2/";
declare options "[midi:on] [nvoices:8]";

import("stdfaust.lib");

//============================================================================
// A physical model of the piano after C. Otey (2007).
//
// Structure (article, Fig. 1):
//   hammer -> two detuned digital-waveguide strings -> bridge -> soundboard
//
// Each string is a velocity-wave delay loop of one round trip (SR/f0),
// closed by the product of its terminations:
//   -1    perfect reflection at the frame pin,
//   Hd    dispersion allpass cascade (stiffness -> inharmonic, stretched
//         partials; the article's Thiran allpass is approximated by a
//         cascade of first-order allpasses with negative coefficient, so
//         high frequencies travel faster, as kappa*d4y/dx4 implies),
//   Hl    loss filter implementing tau(w) = 1/(c1 + c3 w^2): a gain g0
//         (c1, the T60 of the low partials) times a one-pole lowpass (c3),
//   r<1   bridge reflection (bridge impedance ~1000x string impedance);
//         its loss is folded into g0.
// The delay line is shortened to compensate the phase delay of Hd and Hl
// at the fundamental, as the article prescribes.
//
// The hammer's hysteretic felt F(u) = F0 u^p (1 + alpha du/dt) is commuted
// into its perceptual effect: a raised-cosine force pulse whose duration
// shrinks and whose spectrum brightens with hammer velocity (p in 2..4
// makes loud notes disproportionately bright).
//
// The soundboard is the article's feedback delay network: 4 delay lines,
// Hadamard feedback matrix, per-line frequency-dependent losses, a sharp
// ~100 Hz highpass (bending waves slower than sound in air below it), and
// two decorrelated output taps for stereo.
//============================================================================

//---------------------------------- controls --------------------------------
freq = hslider("freq [unit:Hz]", 220, 27.5, 4186, 0.01);
gain = hslider("gain", 0.7, 0, 1, 0.01);
// hammer velocity
gate = button("gate");

stiffness = hslider("v:piano/[0]stiffness", 0.25, 0, 0.9, 0.01);
t60 = hslider("v:piano/[1]t60 [unit:s]", 14, 1, 30, 0.1);
damping = hslider("v:piano/[2]damping", 0.25, 0, 0.9, 0.01);
detune = hslider("v:piano/[3]detune [unit:cents]", 1.2, 0, 10, 0.1);
direct = hslider("v:piano/[4]direct", 0.1, 0, 1, 0.01);
sbT60 = hslider("v:soundboard/[0]sb_t60 [unit:s]", 0.4, 0.1, 2, 0.01);
sbDamp = hslider("v:soundboard/[1]sb_damp [unit:Hz]", 4500, 500, 12000, 1);
volume = hslider("v:piano/[5]volume", 0.5, 0, 1, 0.01);

//---------------------------------- hammer ----------------------------------
// Raised-cosine force pulse: contact time ~1-3 ms, shorter for high notes
// and hard hits; brightness follows velocity (the felt stiffens, p > 1).
trig = gate:ba.impulsify;
timer = (+(1):*(1-trig))~_:/(ma.SR);
// seconds since key-on
// Contact shortens with pitch (~2.5 ms in the bass, ~0.3 ms at C8): the
// pulse's first spectral null sits at 2/tc, and a treble string is only
// excited at all if that null lies above its fundamental.
tc = (0.00025+0.0018*(220/freq)^(0.6))*(1.35-0.6*gain):max(0.0002):min(0.0035);
pulse = 0.5*(1-cos(2*ma.PI*timer/tc))*(timer<tc);
// The dcblocker keeps the excitation zero-mean: the folded string loop has
// a DC gain of 1/(1-g0), and a unipolar force pulse would pile up there.
// The (f/220)^0.25 term leans against the shorter pulse's lower energy so
// the keyboard stays roughly level.
hammer = pulse*gain^(1.5)*min(2.5, (freq/220)^(0.25)):fi.lowpass(1, 700+11000*gain*gain):fi.dcblocker;

//---------------------------------- string ----------------------------------
nAP = 4;
// dispersion allpass sections per string

// The excitation is highpassed at f0/4 before entering the loop: the loop's
// DC gain is 1/(1-g0) -- in the thousands for short treble strings -- so any
// sub-harmonic content in the pulse would pile up over the round trips.
// Filtering outside the loop leaves the loop's tuning and losses untouched.
string(f0) = fi.highpass(2, f0*0.25):(+:de.fdelay4(4096, dl):dispersion:lossFilter)~*(g0)
    with {
        // Dispersion: allpass coefficient grows with pitch, as inharmonicity
        // B does on a real piano (short stiff treble strings). The magnitude is
        // capped by the delay budget: the highest notes have loops of only a
        // dozen samples, and the cascade's own phase delay must fit inside.
        w = 2*ma.PI*f0/ma.SR;
        budget = max(0.5, (ma.SR/f0-4)/nAP);
        // per-section delay budget
        alim = max(0, (budget-1)/(budget+1));
        a = 0-min(min(0.75, stiffness*sqrt(f0/1000)), alim);
        ap = fi.tf1(a, 1, a);
        dispersion = seq(i, nAP, ap);
        // Exact phase delay of the cascade at the fundamental (not at DC: the
        // whole point of the filter is that those differ).
        apDelay = nAP*(atan2(sin(w), a+cos(w))-atan2(a*sin(w), 1+a*cos(w)))/w;

        // Loss: g0 sets tau at low frequency (c1 term, bridge loss included),
        // the one-pole lowpass adds the w^2 term (c3).
        g0 = exp(-6.91/(t60*f0));
        // The one-pole coefficient shrinks with pitch: a fixed coefficient
        // takes a fixed bite per round trip, and short treble strings make
        // thousands of round trips per second -- a mid-range setting would
        // kill a C8 in milliseconds. Scaling by 300/f0 keeps the *rate* of
        // high-frequency loss (the c3 w^2 term) in a realistic range across
        // the keyboard.
        s = damping*min(1, 300/f0);
        lossFilter = *(1-s):+~*(s);
        lossDelay = atan2(s*sin(w), 1-s*cos(w))/w;
        // exact, at f0

        // One round trip, minus what the filters and the feedback already delay.
        dl = max(2, ma.SR/f0-apDelay-lossDelay-1);
    };

cents(c) = 2^(c/1200);

// Two strings per note, detuned around f0: their beating gives the piano's
// two-stage decay; both terminate on the same bridge.
bridge = hammer<:string(freq*cents(0-detune*0.5)), string(freq*cents(detune*0.5)):>*(0.5);

//-------------------------------- soundboard --------------------------------
// 4x4 FDN, Hadamard feedback, per-line losses g_i = 10^(-3 d_i / (SR*T60))
// and a lowpass so decay shortens with frequency, as measured soundboards do.
sbDelays(0) = 1123;
sbDelays(1) = 1471;
sbDelays(2) = 1811;
sbDelays(3) = 2287;

soundboard(x) = loop~si.bus(4):mixdown
    with {
        // ro.hadamard is the library's butterfly Hadamard; it is unnormalized
        // (entries +/-1, so a gain of sqrt(4) = 2), hence the 0.5 per line to
        // keep the matrix orthonormal and the loop lossless-at-most.
        line(i) = *(10^(-3.0*sbDelays(i)/(ma.SR*sbT60))):fi.lowpass(1, sbDamp):de.delay(4096, sbDelays(i));
        // Inject after the matrix: adding x before it would cancel on three of
        // the four Hadamard rows and feed only one line.
        loop = ro.hadamard(4):par(i, 4, *(0.5):+(x*0.5):line(i));
        // Two decorrelated taps -> stereo; sharp highpass at the ~100 Hz
        // bending-wave cutoff, gentle lift of the dense low-mid resonances.
        shape = fi.highpass(4, 95):fi.peak_eq(3, 150, 180);
        mixdown(y1, y2, y3, y4) = (y1-y3:shape), (y2-y4:shape);
    };

//---------------------------------- output ----------------------------------
process = bridge<:_, soundboard:mix
    with {
        mix(d, l, r) = (d*direct+l)*volume, (d*direct+r)*volume;
    };
```


## oteyPianoV2

```faust
declare name "OteyPiano";
declare author "Faust port of C. Otey's piano model (Stanford Ph210, 2007) by Claude Fable AI";
declare reference "http://large.stanford.edu/courses/2007/ph210/otey2/";
declare options "[midi:on] [nvoices:8]";

import("stdfaust.lib");

//============================================================================
// A physical model of the piano, ported from C. Otey's original C code
// (piano.cpp / dwgs.cpp / filter.cpp / reverb.cpp, December 2007).
//
//   hammer pulse -> strike-point comb -> up to 3 detuned waveguide strings
//   -> bridge (impedance-ratio reflection) -> 8-line circulant FDN
//      soundboard -> stereo taps
//
// The physical string parameters (length, radius, tension, impedance Z,
// inharmonicity B) follow piano.cpp's closed-form fits in the note's
// frequency; the loss filter and the dispersion allpass use filter.cpp's
// exact designs.  The hammer is commuted to a velocity-shaped pulse (the
// original integrates the hysteretic felt ODE at 3x oversampling; its
// perceptual effect -- shorter, brighter, disproportionately loud contact
// at high velocity -- is kept).  Strings per note (1 bass / 2 mid / 3
// treble) and their detune {1, 1.0003, 0.9996} are the original's TUNE.
//============================================================================

freq = hslider("freq [unit:Hz]", 220, 27.5, 4186, 0.01);
gain = hslider("gain", 0.7, 0, 1, 0.01);
// hammer velocity
gate = button("gate");

c1 = hslider("v:piano/[0]c1 [tooltip:string loss, low partials]", 0.5, 0.05, 2, 0.01);
c3 = hslider("v:piano/[1]c3 [tooltip:string loss, high partials]", 5.85, 0.5, 30, 0.05);
direct = hslider("v:piano/[2]direct", 0.06, 0, 1, 0.01);
volume = hslider("v:piano/[3]volume", 0.7, 0, 1, 0.01);

//------------------------- physical string parameters -----------------------
// Straight from Piano::Piano() in piano.cpp.
f0c = 27.5;
lr = log(freq/f0c)/log(4192.0/f0c);
// 0..1 across the keyboard
Lstr = 0.04+1.4/(1+exp(-3.4+1.4*log(freq/f0c)));
rstr = 0.002*(1+0.6*log(freq/f0c))^(-1.4);
// string radius (m)
rhoL = ma.PI*rstr*rstr*7850;
// linear mass density
Tstr = (2*Lstr*freq)^2*rhoL;
// tension
Zstr = sqrt(Tstr*rhoL);
// string impedance
Zb = 4000;
// bridge impedance
rcore = min(rstr, 0.0006);
// wound bass: steel core
Bstiff = ma.PI^3*200e9*rcore^4/(4*Lstr*Lstr*Tstr);
// inharmonicity

// 1 string below midi 31, 2 below 41, 3 above -- computed from freq.
midinote = 69+12*log(freq/440)/log(2);
nstr = 1+(midinote>=31)+(midinote>=41);
ZbEff = Zb+(nstr-1)*Zstr;
// Velocity-wave reflection at the bridge junction, and the transmission
// that drives the soundboard (piano.cpp's 2Z/(Z*nstrings+Zb)).
rBridge = (ZbEff-Zstr)/(ZbEff+Zstr);
outCoupling = 2*Zstr/(Zstr*nstr+Zb);

//---------------------------------- hammer ----------------------------------
trig = gate:ba.impulsify;
timer = (+(1):*(1-trig))~_:/(ma.SR);
// seconds since key-on
tc = (0.0002+0.0009*(220/freq)^(0.6))*(1.35-0.6*gain):max(0.0002):min(0.0035);
pulse = 0.5*(1-cos(2*ma.PI*timer/tc))*(timer<tc);
// Strike point at 1/7 of the string (piano.cpp's hp): the wave reflected
// from the near pin returns inverted after hp/f seconds, notching every
// 7th partial -- the comb the ear knows a piano by.
hp = 1.0/7.0;
strikeComb = _<:_, de.fdelay2(1024, hp*ma.SR/freq):-;
// Zero-mean, velocity-brightened excitation (commuted hammer).
// The final highpass keeps sub-harmonics out of the string loops (their DC
// gain is enormous); it lives here, on the excitation, NOT inside the loops,
// where its phase lead would detune them.
hammer = pulse*gain^(1.5)*min(2.5, (freq/220)^(0.25)):fi.lowpass(1, 1400+16000*gain*gain):strikeComb:fi.dcblocker:fi.highpass(2, freq*0.25);

//---------------------------------- string ----------------------------------
// One folded waveguide loop per string: delay, Thiran dispersion, loss
// filter, bridge reflection.  Filters use filter.cpp's exact designs, and
// the delay line is shortened by their measured phase delay at f0.

// Thiran allpass section delay from filter.cpp's empirical Db(B,f,M).
thiranD(f, M) = exp(Cd-Ikey*kd)
    with {
        C1 = ba.if(M==4, 0.069618, 0.071089);
        C2 = ba.if(M==4, 2.0427, 2.1074);
        k1 = ba.if(M==4, -0.00050469, -0.0026580);
        k2 = ba.if(M==4, -0.0064264, -0.014811);
        k3 = ba.if(M==4, -2.8743, -2.9018);
        logB = log(Bstiff);
        kd = exp(k1*logB*logB+k2*logB+k3);
        Cd = exp(C1*logB+C2);
        Ikey = log(f*2^(1.0/12.0)/27.5)/log(2^(1.0/12.0));
    };

// One string's forward path: delay, Thiran dispersion, loss filter.  The
// bridge reflection is NOT folded in here any more -- it happens at the
// shared junction in bridge below, so the strings can couple.
stringBody(f0) = de.fdelay4(4096, dl):dispersion:lossFilter
    with {
        w = 2*ma.PI*f0/ma.SR;

        // Dispersion: 4 Thiran sections below 400 Hz, 1 above (dwgs.cpp), each
        // of delay D; bypassed when D <= 1, as in thiriandispersion().
        M = ba.if(f0>400, 1, 4);
        D = thiranD(f0, M);
        active(i) = (D>1)&((i==0)|(f0<=400));
        a1t = -2*(D-2)/(D+1);
        a2t = (D-1)*(D-2)/((D+1)*(D+2));
        sec(i) = fi.tf2(select2(active(i), 1, a2t),
            select2(active(i), 0, a1t),
            select2(active(i), 0, 1),
            select2(active(i), 0, a1t),
            select2(active(i), 0, a2t));
        dispersion = seq(i, 4, sec(i));
        // Exact phase delay of one active section at f0.
        pdSec = 0-(atan2(0-(a1t*sin(w)+sin(2*w)), a2t+a1t*cos(w)+cos(2*w))-atan2(0-(a1t*sin(w)+a2t*sin(2*w)), 1+a1t*cos(w)+a2t*cos(2*w)))/w:+(2*ma.PI/w*((a2t+a1t*cos(w)+cos(2*w))<0));
        // unwrap
        dispDelay = M*pdSec*(D>1);

        // Loss filter, filter.cpp's loss(): H(z) = g(1+a1)/(1 + a1 z^-1) with
        // g = 1 - c1/f0 and a1 from c3 -- the tau(w) = 1/(c1 + c3 w^2) design.
        lg = 1-c1/f0;
        bb = 4*c3+f0;
        a1l = (0-bb+sqrt(bb*bb-16*c3*c3))/(4*c3);
        lossFilter = fi.tf1(lg*(1+a1l), 0, a1l);
        pdLoss = atan2(0-a1l*sin(w), 1+a1l*cos(w))/w;

        dl = max(2, ma.SR/f0-dispDelay-pdLoss-1);
    };

// The original's TUNE[3] = {1, 1.0003, 0.9996}; extra strings are silent
// where the register uses fewer.  All strings meet the bridge at ONE
// scattering junction (dwgs.cpp shares the load across them): the wave
// reflected into string k is o_k - t*S, with S the sum of the incoming
// string velocities and t = 2Z/(nZ+Zb).  For one string this reduces to
// the (Zb-Z)/(Zb+Z) reflection; for two or three, the in-phase motion
// pours energy into the bridge and dies fast while the detuned strings
// drift out of phase and sustain -- the piano's two-stage decay.
tJ = 2*Zstr/(Zstr*nstr+Zb);
bridge = (couple~si.bus(3)):sumS*100
    with {
        on2 = nstr>=2;
        on3 = nstr>=3;
        sumS(o1, o2, o3) = tJ*(o1+o2*on2+o3*on3);
        couple(o1, o2, o3) = stringBody(freq, hammer+o1-s), stringBody(freq*1.0003, hammer+o2-s), stringBody(freq*0.9996, hammer+o3-s)
            with {
                s = sumS(o1, o2, o3);
            };
    };

//-------------------------------- soundboard --------------------------------
// reverb.cpp verbatim: 8 delay lines, circulant feedback matrix with first
// row {a, 1+a, a, ..., a}, a = -1/4 (all eigenvalues on the unit circle),
// and a loss(Fs/len, 20, 20) filter per line.  The original sums the lines
// with alternating +/-1/8 into mono; a second, differently alternating tap
// gives an equally valid decorrelated channel for stereo.
sbLen(0) = 37;
sbLen(1) = 87;
sbLen(2) = 181;
sbLen(3) = 271;
sbLen(4) = 359;
sbLen(5) = 592;
sbLen(6) = 687;
sbLen(7) = 721;

soundboard(x) = (fb~si.bus(8)):taps
    with {
        aC = -0.25;
        lossLine(k) = fi.tf1(lg*(1+a1l), 0, a1l)
            with {
                f0 = ma.SR/sbLen(k);
                lg = 1-20.0/f0;
                bb = 4*20.0+f0;
                a1l = (0-bb+sqrt(bb*bb-16.0*20.0*20.0))/(4*20.0);
            };
        line(k) = de.delay(1024, sbLen(k)):lossLine(k);
        fb(o0, o1, o2, o3, o4, o5, o6, o7) = line(0, x+aC*s+o1), line(1, x+aC*s+o2), line(2, x+aC*s+o3), line(3, x+aC*s+o4), line(4, x+aC*s+o5), line(5, x+aC*s+o6), line(6, x+aC*s+o7), line(7, x+aC*s+o0)
            with {
                s = o0+o1+o2+o3+o4+o5+o6+o7;
            };
        taps(o0, o1, o2, o3, o4, o5, o6, o7) = 0.5/8*(o0-o1+o2-o3+o4-o5+o6-o7), 0.5/8*(o0+o1-o2-o3+o4+o5-o6-o7);
    };

//---------------------------------- output ----------------------------------
process = bridge<:_, soundboard:mix
    with {
        mix(d, l, r) = (d*direct+l)*volume, (d*direct+r)*volume;
    };
```


## sawtoothLab

```faust
declare name "sawtoothLab";
declare version "0.0";
declare author "JOS, revised by RM";
declare description "An application demonstrating the different sawtooth oscillators of Faust.";

import("stdfaust.lib");

process = dm.sawtooth_demo;
```


## virtualAnalog

```faust
declare name "VirtualAnalog";
declare version "0.0";
declare author "JOS, revised by RM";
declare description "Virtual analog oscillator demo application.";

import("stdfaust.lib");

process = dm.virtual_analog_oscillator_demo;
```


## virtualAnalogLab

```faust
declare name "virtualAnalogLab";

import("stdfaust.lib");

process = vgroup("[1]", dm.virtual_analog_oscillator_demo):vgroup("[2]", dm.moog_vcf_demo):vgroup("[3]", dm.spectral_level_demo)// See also: vgroup("[3]", dm.fft_spectral_level_demo(32))
<:_, _;
```
