# reverb


## dattorro

```faust
declare name "dattorro";
declare version "0.1";
declare author "Jakob Zerbian";
declare description "Dattorro demo application.";

import("stdfaust.lib");

process = dm.dattorro_rev_demo;
```


## fdnRev

```faust
declare name "fdnRev";
declare version "0.0";
declare author "JOS, Revised by RM";
declare description "A feedback delay network reverb.";

import("stdfaust.lib");

process = dm.fdnrev0_demo(16, 5, 3);
```


## freeverb

```faust
declare name "freeverb";
declare version "0.0";
declare author "RM";
declare description "Freeverb demo application.";

import("stdfaust.lib");

process = dm.freeverb_demo;
```


## greyhole

```faust
declare name "greyhole";
declare version "0.1";
declare author "GRAME";
declare description "Greyhole demo application.";

import("stdfaust.lib");

process = dm.greyhole_demo;
```


## jprev

```faust
declare name "jprev";
declare version "0.1";
declare author "GRAME";
declare description "Jprev demo application.";

import("stdfaust.lib");

process = dm.jprev_demo;
```


## kb_rom_rev1

```faust
declare name "kb_rom_rev1";
declare version "0.1";
declare author "Luca Spanedda";
declare description "Keith Barr reverb effect rom_rev1 demo application.";

import("stdfaust.lib");

process = dm.kb_rom_rev1_demo;
```


## reverbDesigner

```faust
declare name "reverbDesigner";
declare version "0.1";
declare author "JOS";
declare description "Workbench for building a custom Feedback Delay Network (FDN) Reverebator";

import("stdfaust.lib");

N = 16;
// Feedback Delay Network (FDN) order (power of 2, 2 to 16)
NB = 5;
// Number of T60-controlled frequency-bands (3 or more)
BSO = 3;
// Order of each lowpass/highpass bandsplit (odd positive integer)

process = dm.fdnrev0_demo(N, NB, BSO);
```


## reverbTank

```faust
declare name "reverbTank";
declare version "0.1";
declare author "David Braun";

import("stdfaust.lib");

process = dm.reverbTank_demo;
```


## reverbTester

```faust
declare name "reverbTester";
declare version "0.0";
declare author "RM";
declare description "Handy test inputs for reverberator demos below.";

import("stdfaust.lib");

process = dm.stereo_reverb_tester;
```


## springreverb

```faust
declare name "springreverb";
declare version "0.1";
declare author "Daniel Leonov";
declare description "Spring reverb demo application.";

import("stdfaust.lib");

process = dm.springreverb_demo;
```


## vital_rev

```faust
declare name "vital_rev";
declare version "0.1";
declare author "David Braun";
declare description "Vital demo application.";

import("stdfaust.lib");

process = dm.vital_rev_demo;
```


## zitaRev

```faust
declare name "zitaRev";
declare version "0.0";
declare author "JOS, Revised by RM";
declare description "Example GUI for zita_rev1_stereo (mostly following the Linux zita-rev1 GUI).";

import("stdfaust.lib");

process = dm.zita_rev1;
```


## zitaRevFDN

```faust
declare name "zitaRevFDN";
declare version "0.0";
declare author "JOS, Revised by RM";
declare description "Reverb demo application based on zita_rev_fdn.";

import("stdfaust.lib");

process = dm.zita_rev_fdn_demo;
```
