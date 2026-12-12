# phasing


## flanger

```faust
declare name "flanger";
declare version "0.0";
declare author "JOS, revised by RM";
declare description "Flanger effect application.";

import("stdfaust.lib");

process = dm.flanger_demo;
```


## phaser

```faust
declare name "phaser";
declare version "0.0";
declare author "JOS, revised by RM";
declare description "Phaser demo application.";

import("stdfaust.lib");

process = dm.phaser2_demo;
```


## phaserFlangerLab

```faust
declare name "phaserFlangerLab";

import("stdfaust.lib");

fx_stack = vgroup("[1]", dm.sawtooth_demo)<:vgroup("[2]", dm.flanger_demo):vgroup("[3]", dm.phaser2_demo);

level_viewer(x, y) = attach(x, vgroup("[4]", dm.spectral_level_demo(x+y))), y;

process = fx_stack:level_viewer;
```
