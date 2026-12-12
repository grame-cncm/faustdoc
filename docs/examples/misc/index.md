# misc


## UITester

```faust
declare name "UITester";
declare version "1.0";
declare author "O. Guillerminet";
declare license "BSD";
declare copyright "(c) O. Guillerminet 2012";

vbox = vgroup("vbox", checkbox("check1"), checkbox("check2"), nentry("knob0[style:knob]", 60, 0, 127, 0.1));

sliders = hgroup("sliders", vslider("vslider1", 60, 0, 127, 0.1), vslider("vslider2", 60, 0, 127, 0.1), vslider("vslider3", 60, 0, 127, 0.1));

knobs = hgroup("knobs", vslider("knob1[style:knob]", 60, 0, 127, 0.1), vslider("knob2[style:knob]", 60, 0, 127, 0.1), vslider("knob3[style:knob]", 60, 0, 127, 0.1));

smallhbox1 = hgroup("small box 1", vslider("vslider5 [unit:Hz]", 60, 0, 127, 0.1), vslider("vslider6 [unit:Hz]", 60, 0, 127, 0.1), vslider("knob4[style:knob]", 60, 0, 127, 0.1), nentry("num1 [unit:f]", 60, 0, 127, 0.1), vbargraph("vbar1", 0, 127));

smallhbox2 = hgroup("small box 2", vslider("vslider7 [unit:Hz]", 60, 0, 127, 0.1), vslider("vslider8 [unit:Hz]", 60, 0, 127, 0.1), vslider("knob5[style:knob]", 60, 0, 127, 0.1), nentry("num2 [unit:f]", 60, 0, 127, 0.1), vbargraph("vbar2", 0, 127));

smallhbox3 = hgroup("small box 3", vslider("vslider9 [unit:Hz]", 60, 0, 127, 0.1), vslider("vslider10 [unit:m]", 60, 0, 127, 0.1), vslider("knob6[style:knob]", 60, 0, 127, 0.1), nentry("num3 [unit:f]", 60, 0, 127, 0.1), vbargraph("vbar3", 0, 127));

subhbox1 = hgroup("sub box 1", smallhbox2, smallhbox3);

vmisc = vgroup("vmisc", vslider("vslider4 [unit:Hz]", 60, 0, 127, 0.1), button("button"), hslider("hslider [unit:Hz]", 60, 0, 127, 0.1), smallhbox1, subhbox1, hbargraph("hbar", 0, 127));

hmisc = hgroup("hmisc", vslider("vslider4 [unit:f]", 60, 0, 127, 0.1), button("button"), hslider("hslider", 60, 0, 127, 0.1), nentry("num [unit:f]", 60, 0, 127, 0.1), vbargraph("vbar", 0, 127), hbargraph("hbar", 0, 127));

//------------------------- Process --------------------------------

process = tgroup("grp 1", vbox, sliders, knobs, vmisc, hmisc);
```


## autopan

```faust
//--------------------------autopan----------------------------
//
// For a stereo input, adjust the left and right gains
// according to rate-synced sine oscillators. This example is
// reverse-engineered from Ableton Live's "Auto Pan" audio
// effect. We don't implement the "spin" feature in which
// the two LFOs could have different frequencies.
// We also don't use other LFOs such as triangle/square/noise.
//
// #### Usage
//
// 
// si.bus(2) : autopan(amount, rate, phase, shape) : si.bus(2)
// 
//
// Where:
//
// * amount: adjusts the amount of LFO modulation that is
//    applied to incoming signals
// * rate: sets the frequency of the LFO in Hertz
// * phase: adjusts the amount of the offset between the
//    waveforms for the left and right channel. At 180,
//    the LFOs will be perfectly out of phase. For other
//    values, you will hear more moments where the
//    overall volume is reduced
// * shape: turning shape up pushes the waveforms to their
//    upper and lower limits, "hardening" their shape
//------------------------------------------------------------
import("stdfaust.lib");

autopan(amount, rate, phase, shape) = _*gainLeft, _*gainRight
    with {

        // A saturator
        // Assume x is a signal between -1 and 1. This function
        // pushes the output towards -1 and 1. As the shape
        // parameter goes from 0 to 1, an input sine will become
        // closer to a square. If shape is zero, then the
        // function doesn't change the input signal.
        saturator(shape, x) = result
            with {
                // It's ok to replace tanh with another saturator
                result = x, ma.tanh(x*10.):it.interpolate_linear(shape);
            };

        phase2Gain(phase) = os.oscp(rate, phase):saturator(shape)// comment out this line to remove the saturator
        :it.remap(-1., 1., 1.-amount, 1.);

        gainLeft = 0.:phase2Gain;
        gainRight = phase:ma.deg2rad:phase2Gain;
    };

amount = hslider("[0]Amount[style:knob]", 0., 0., 1., .001);
rate = hslider("[1]Rate[style:knob][unit:Hz][scale:log]", 1., .05, 90., .001);
phase = hslider("[2]Phase[style:knob][unit:deg]", 180., 0., 360., 15):si.smoo;
shape = hslider("[3]Shape[style:knob]", 0., 0., 1., 0.001):si.smoo;

process = hgroup("Auto Pan", autopan(amount, rate, phase, shape));
```


## capture

```faust
declare name        "capture";
declare version     "1.0";
declare author      "Grame";
declare license     "BSD";
declare copyright   "(c)GRAME 2006";

//-------------------------------------------------
//       Capture : record up to 8s of sound and
//        playback the recorded sound in loop
//-------------------------------------------------

import("stdfaust.lib");

B = button("Capture");
// Capture sound while pressed
I = int(B);
// convert button signal from float to integer
R = (I-I')<=0;
// Reset capture when button is pressed
D = (+(I):*(R))~_;
// Compute capture duration while button is pressed: 0..NNNN0..MMM

capture = *(B):(+:de.delay(8*65536, D-1))~*(1.0-B);

level = hslider("level (db)", 0, -96, 4, 0.1):ba.db2linear:si.smoo;

process = vgroup("Audio Capture", capture:*(level));
```


## drumkit

```faust
//-------------------------------------------------
//    A simple, fully generative
//    drum machine
//-------------------------------------------------

import("stdfaust.lib");

drumkit(gate, ks, ss, hs) = k_seq, s_seq, h_seq:>/(3)
    with {
        N = outputs(ks);
        env = en.ar(0.001, 0.05);
        kick(g) = g:env:*(os.osc(100));
        snare(g) = g:env:*(no.noise:fi.low_shelf(-60, 3000));
        hihat(g) = g:env:*(no.noise:fi.highpass(3, 10000));
        sequencer(t) = t:ba.selectn(N, gate:ba.pulse_countup_loop(N-1, 1)):*(gate:mem);
        k_seq = sequencer(ks):kick;
        s_seq = sequencer(ss):snare;
        h_seq = sequencer(hs):hihat;
    };

drumkit_ui(n) = drumkit(attach(gate, nn), ks, ss, hs)
    with {
        gate = ba.pulse(ba.tempo(bpm));
        ks = par(i, n, checkbox("v:Drum kit/h:[0]kick/%2i"));
        ss = par(i, n, checkbox("v:Drum kit/h:[1]snare/%2i"));
        hs = par(i, n, checkbox("v:Drum kit/h:[2]hihat/%2i"));
        bpm = hslider("v:Drum kit/[4]BPM", 350, 10, 800, 1);
        mon = par(i, n, hbargraph("v:Drum kit/h:[3]seq/%2i[style:led]", 0, 1));
        nn = 1:ba.selectoutn(n, gate:ba.pulse_countup_loop(n-1, 1)):mon:>_;
    };

drumkit_ui_demo = drumkit_ui(15)<:(_, _);

process = drumkit_ui_demo;
```


## inlooper

```faust
//--------------------------inlooper----------------------------
//
// # inlooper
//
// A simple looper that allows capture, playback, reversing, and looping with speed control from a mono input. 
// It wraps around when the end of the capture section is reached. 
// The loop start and end positions, as well as the playback direction can be controlled.
// A horizontal bar graph displays the current playback position within the loop.
//
// #### Usage
//
// 
// _ : inlooper(length) : _;
// 
// Where:
//
// * length: the loop duration in samples (constant numerical expression). 
//
//------------------------------------------------------------

import("stdfaust.lib");

declare name      "inlooper";
declare version   "1.0";
declare author    "Grame";
declare license   "BSD";
declare copyright "(c)GRAME 2025";

inlooper(length, x) = attach(rwtable(length, 0.0, rec_index, x, loop_index), pos)
    with {

        // User controls
        speed = hslider("h:Controls/[3]Speed", 1, 0.2, 5, 0.01);
        // Slider to control playback speed
        record = button("h:Controls/[4]Record");
        // Button to start/stop recording
        play = checkbox("h:Controls/[5]Play/Stop");
        // Checkbox to start/stop playback
        reverse = checkbox("h:Controls/[6]Reverse");
        // Checkbox to play in reverse

        // Loop start and end positions with smoothing (scaled to the captured input length) 
        loop_start = length*hslider("[1]Loop_start", 0, 0, 1, 0.01):si.smoo;
        loop_end = length*hslider("[2]Loop_end", 1, 0, 1, 0.01):si.smoo;

        // Index counter that tracks recording position
        rec_index = (+(1):%(length))~*(record);

        // Current playback position within the loop
        loop_index = min_loop_pos+ma.modulo(index, max(ma.EPSILON, loop_length))
            with {

                // Minimum loop position
                min_loop_pos = min(loop_start, loop_end);

                // Loop duration
                loop_length = abs(loop_end-loop_start);

                // Playback speed with direction
                read_speed = speed*ba.if(reverse, -1, 1);

                // Index counter that tracks playback position
                index = windex
                    letrec {
                        'windex = windex+play*read_speed;
                    };
            };

        // Display playback position as a horizontal bar graph
        pos = (loop_index/length):hbargraph("[7]Position", 0, 1);
    };

process = inlooper(MAX_LENGTH)
    with {
        MAX_LENGTH = 5*44100;
        // 5 seconds at 44100 Hz, has to be a constant
    };
```


## matrix

```faust
declare name      "matrix";
declare version   "1.0";
declare author    "Grame";
declare license   "BSD";
declare copyright "(c)GRAME 2006";

//-----------------------------------------------
// Audio Matrix : N inputs x M outputs
//-----------------------------------------------

import("stdfaust.lib");

Fader(in) = ba.db2linear(vslider("Input %in", -10, -96, 4, 0.1));
Mixer(N, out) = hgroup("Output %out", par(in, N, *(Fader(in))):>_);
Matrix(N, M) = tgroup("Matrix %N x %M", par(in, N, _)<:par(out, M, Mixer(N, out)));

process = Matrix(8, 8);
```


## midiTester

```faust
declare name      "midiTester";
declare version   "1.0";
declare author    "Vincent Rateau, GRAME";
declare license   "GPL v3";
declare reference "www.sonejo.net";

// FAUST MIDI TESTER

process = *(1), (vgroup("FAUST MIDI TESTER", hgroup("[1]", controltester, controlchantester, noteontester, noteonchantester, noteofftester, noteoffchantester, keypresschantester, midiclocktester), hgroup("[2]", kattester, katchantester, pctester, pcchantester, chattester, chatchantester, pitchwheeltester, pitchwheelchantester):>_)):attach;

///////////////////////////

// Ctrl tester (ctrl ): tester(midi in, midi out)
controltester = vgroup("CTRL IN/OUT", valuetest(50, 51), booltest(100, 101))
    with {
        valuetest(i, o) = hslider("Ctrl Value IN (Ctrl %i) [midi:ctrl %i]", 60, 0, 127, 1):hbargraph("Ctrl Value OUT (Ctrl %o) [midi:ctrl %o]", 0, 127);
        booltest(i, o) = checkbox("Ctrl Bool IN (Ctrl %i) [midi:ctrl %i]"):hbargraph("Ctrl Bool OUT (Ctrl %o) [midi:ctrl %o]", 0, 1);
    };

// Ctrl Chan tester (ctrl chan): tester(midi in, midi out)
controlchantester = vgroup("CTRL CHAN IN/OUT", valuetest(50, 2, 74, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("Ctrl Value IN (Ctrl %i Channel %ic) [midi:ctrl %i %ic]", 60, 0, 127, 1):hbargraph("Ctrl Value OUT (Ctrl %o) Channel OUT(Chan %oc) [midi:ctrl %o %oc]", 0, 127);
    };

// Note tester (keyon) : tester(midi in, midi out)
noteontester = vgroup("NOTE ON IN/OUT", valuetest(50, 51), booltest(100, 101))
    with {
        valuetest(i, o) = hslider("NoteOn Value IN (Note %i) [midi:keyon %i]", 60, 0, 127, 1):hbargraph("NoteOn Value OUT (Note %o) [midi:keyon %o]", 0, 127);
        booltest(i, o) = checkbox("NoteOn Bool IN (Note %i) [midi:keyon %i]"):hbargraph("NoteOn Bool OUT (Note %o) [midi:keyon %o]", 0, 1);
    };

// Note Chan tester (keyon) : tester(midi in, midi out)
noteonchantester = vgroup("NOTE ON CHAN IN/OUT", valuetest(50, 2, 51, 3), booltest(50, 2, 101, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("NoteOn Value IN (Note %i Channel %ic) [midi:keyon %i %ic]", 60, 0, 127, 1):hbargraph("NoteOn Value OUT (Note %o Chan %oc) [midi:keyon %o %oc]", 0, 127);
        booltest(i, ic, o, oc) = checkbox("NoteOn Chan Bool IN (Note %i Channel %ic) [midi:keyon %i %ic]"):hbargraph("NoteOn Chan Bool OUT (Note %o Channel %oc) [midi:keyon %o %oc]", 0, 1);
    };

// Note tester (keyoff) : tester(midi in, midi out)
noteofftester = vgroup("NOTE OFF IN/OUT", valuetest(50, 51), booltest(100, 101))
    with {
        valuetest(i, o) = hslider("NoteOff Value IN (Note %i) [midi:keyoff %i]", 60, 0, 127, 1):hbargraph("NoteOff Value OUT (Note %o) [midi:keyoff %o]", 0, 127);
        booltest(i, o) = checkbox("NoteOff Bool IN (Note %i) [midi:keyoff %i]"):hbargraph("NoteOff Bool OUT (Note %o) [midi:keyoff %o]", 0, 1);
    };

// Note Chan tester (keyoff) : tester(midi in, midi out)
noteoffchantester = vgroup("NOTE OFF CHAN IN/OUT", valuetest(50, 2, 51, 3), booltest(50, 2, 101, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("NoteOff Value IN (Note %i Channel %ic) [midi:keyoff %i %ic]", 60, 0, 127, 1):hbargraph("NoteOff Value OUT (Note %o Channel %oc) [midi:keyoff %o %oc]", 0, 127);
        booltest(i, ic, o, oc) = checkbox("NoteOff Bool IN (Note %i Channel %ic) [midi:keyoff %i %ic]"):hbargraph("NoteOff Bool OUT (Note %o Channel %oc) [midi:keyoff %o %oc]", 0, 1);
    };

// KeyPress Chan tester (keypress) : tester(midi in, midi out)
keypresschantester = vgroup("KEY PRESS CHAN IN/OUT", valuetest(50, 2, 51, 3), booltest(50, 2, 101, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("Pressure Value IN (Note %i Channel %ic) [midi:keypress %i %ic]", 60, 0, 127, 1):hbargraph("Note Value OUT (Note %o Channel %oc) [midi:keypress %o %oc]", 0, 127);
        booltest(i, ic, o, oc) = checkbox("Pressure Bool IN (Note %i Channel %ic) [midi:keypress %i %ic]"):hbargraph("Pressure Bool OUT (Note %o Channel %oc) [midi:keypress %o %oc]", 0, 1);
    };

// Midisync tester
midiclocktester = vgroup("MIDI SYNC (IN)", clock, startstop)
    with {
        clock = checkbox("MIDI clock signal [midi:clock]");
        startstop = checkbox("MIDI START/STOP [midi:start] [midi:stop]");
    };

// Key Aftertouch tester (keypress) : tester(midi in, midi out)
kattester = vgroup("KEY AFTERTOUCH (KAT) IN/OUT", valuetest(50, 51), booltest(100, 101))
    with {
        valuetest(i, o) = hslider("Note KAT Value IN (Note %i) [midi:keypress %i]", 60, 0, 127, 1):hbargraph("Note KAT Value OUT (Note %o) [midi:keypress %o]", 0, 127);
        booltest(i, o) = checkbox("Note KAT Bool IN (Note %i) [midi:keypress %i]"):hbargraph("Note KAT Bool OUT (Note %o) [midi:keypress %o]", 0, 1);
    };

// Key Aftertouch tester (keypress) : tester(midi in, midi out)
katchantester = vgroup("KEY AFTERTOUCH CHAN (KAT) IN/OUT", valuetest(50, 2, 51, 3), booltest(100, 2, 101, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("Note KAT Value IN (Note %i) (Chan %ic) [midi:keypress %i %ic]", 60, 0, 127, 1):hbargraph("Note KAT Value OUT (Note %o) (Chan %oc) [midi:keypress %o %oc]", 0, 127);
        booltest(i, ic, o, oc) = checkbox("Note KAT Bool IN (Note %i) (Chan %ic) [midi:keypress %i %ic]"):hbargraph("Note KAT Bool OUT (Note %o) (Chan %oc)[midi:keypress %o %oc]", 0, 1);
    };

// ProgramChange tester (pgm) : tester(midi in, midi out)
pctester = vgroup("PROGRAM CHANGE (PC) IN/OUT", valuetest(1, 2), booltest(1, 2))
    with {
        valuetest(i, o) = hslider("ProgramChange Value IN (PC %i) [midi:pgm %i]", 60, 0, 127, 1):hbargraph("ProgramChange Value OUT (PC %o) [midi:pgm %o]", 0, 127);
        booltest(i, o) = checkbox("ProgramChange Bool IN (PC %i) [midi:pgm %i]"):hbargraph("ProgramChange Bool OUT (PC %o) [midi:pgm %o]", 0, 1);
    };

// ProgramChange Chan tester (pgm) : tester(midi in, midi out)
pcchantester = vgroup("PROGRAM CHANGE CHAN (PC) IN/OUT", valuetest(1, 2, 2, 3), booltest(1, 2, 2, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("ProgramChange Value IN (PC %i) (CHAN %ic) [midi:pgm %i %ic]", 60, 0, 127, 1):hbargraph("ProgramChange Value OUT (PC %o) (CHAN %oc) [midi:pgm %o %oc]", 0, 127);
        booltest(i, ic, o, oc) = checkbox("ProgramChange Bool IN (PC %i) (CHAN %ic) [midi:pgm %i %ic]"):hbargraph("ProgramChange Bool OUT (PC %o) (CHAN %oc) [midi:pgm %o %oc]", 0, 1);
    };

// Channel Aftertourch tester (chanpress) : tester(midi in, midi out)
chattester = vgroup("CHANNEL AFTERTOUCH (CHAT) IN/OUT", valuetest(50, 51), booltest(100, 101))
    with {
        valuetest(i, o) = hslider("Note CHAT Value IN (Note %i) [midi:chanpress %i]", 60, 0, 127, 1):hbargraph("Note CHAT Value OUT (Note %o) [midi:chanpress %o]", 0, 127);
        booltest(i, o) = checkbox("Note CHAT Bool IN (Note %i) [midi:chanpress %i]"):hbargraph("Note CHAT Bool OUT (Note %o) [midi:chanpress %o]", 0, 1);
    };

// Channel Aftertourch tester (chanpress) : tester(midi in, midi out)
chatchantester = vgroup("CHANNEL AFTERTOUCH CHAN (CHAT) IN/OUT", valuetest(50, 2, 51, 3), booltest(100, 2, 101, 3))
    with {
        valuetest(i, ic, o, oc) = hslider("Note CHAT Chan Value IN (Note %i) (Chan %ic) [midi:chanpress %i %ic]", 60, 0, 127, 1):hbargraph("Note CHAT Value OUT (Note %o) (Chan %oc) [midi:chanpress %o %oc]", 0, 127);
        booltest(i, ic, o, oc) = checkbox("Note CHAT Bool IN (Note %i) (Chan %ic) [midi:chanpress %i %ic]"):hbargraph("Note CHAT Bool OUT (Note %o) (Chan %oc) [midi:chanpress %o %oc]", 0, 1);
    };

// Pitchwheel tester (pitchwheel) : tester(midi in, midi out)
pitchwheeltester = vgroup("PITCHWHEEL IN/OUT", valuetest, booltest)
    with {
        valuetest = hslider("Pitchwheel Value IN  [midi:pitchwheel]", 0, -8192, 8191, 1):hbargraph("Pitchwheel Value OUT[midi:pitchwheel]", -8192, 8191);
        booltest = checkbox("Pitchwheel Bool IN [midi:pitchwheel]"):hbargraph("Pitchwheel Bool OUT [midi:pitchwheel]", 0, 1);
    };

// Pitchwheel Chan tester (pitchwheel) : tester(midi in, midi out)
pitchwheelchantester = vgroup("PITCHWHEEL CHAN IN/OUT", valuetest(2, 15), booltest(2, 15))
    with {
        valuetest(ic, oc) = hslider("Pitchwheel Value IN (Chan %ic) [midi:pitchwheel %ic]", 0, -8192, 8191, 1):hbargraph("Pitchwheel Value OUT (Chan %oc)[midi:pitchwheel %oc]", -8192, 8191);
        booltest(ic, oc) = checkbox("Pitchwheel Bool IN (Chan %ic) [midi:pitchwheel %ic]"):hbargraph("Pitchwheel Bool OUT (Chan %oc) [midi:pitchwheel %oc]", 0, 1);
    };
```


## paradigma

```faust
// Modulation synthesis with sparse convolution filter and IR matched noise
// ========================================================================
//
// A "3D" oscillator oscillating on x,y,z axis, with the radius differential of x,y going 
// into a triangular filter along with optional IR matched synched noise, followed by magnetic distortion.
//
// Good for a variety of semi-natural sounds and very quick sound dialing due to few and meaningful parameters.
//
// The y axis oscillation is set by MIDI pitch, x and z are detuned by just ratios.
// The oscillator is retuned if x-ratio is negative.
// Feedback acts on the individual oscillations.
//  
//
// Three weighted (differentiated) copies with time varying shifts are summed in a lossy integrator
// ( sparse convolution ), followed by a peak resonance filter.
//
// The convolution tabs would give a (variyng) triangle impulse response if integrated twice,
// with a -12 dB/octave rolloff and varying regular notches.
// Here only one integrator is used. 
// The changeing filter shape gives pseudo naturally moving notches with a spectral tilt,
// and spreads the phases anti-causal in respect to the time response peak.
// This resembles a spreading waveform or changing excitation in several accoustic instruments.
//
// The symmetry parameter controls the falling edge between nearly immediate steep edge 
// and symmetric triangle pulse for different excitations / timbres.
//
// The "adaptive" parameter steers how the filter follows pitch and envelope.
// Q adds an additional peak resonance, followed by an additional high pass and magnetic pickup shaper.
// An additional one pole lowpass is hard wired to velocity 8and pitch).
//
// The envelope is hard wired to the oscillations amplitudes and the rise time of the filter.
//
// LFO is wired to pitch.
//
// Inspired by the history of sound synthesis, namely Trautonium, Mini Moog, Roland Juno, Phase Modulation Synthesis,
// Variophon Wind Instrument Synthesizer, Physical Modeling, and the work of Thomas D. Rossing.
//
// gm 2020, 2026-8-24 (this version)
//
//
//
// References:
// Kot, Vítězslav. (2006). DIGITAL SOUND EFFECTS ECHO AND REVERB BASED ON NON EXPONENTIALLY DECAYING COMB FILTER. 
// https://en.wikipedia.org/wiki/Variophon 
// Parker, Julian & Zavalishin, Vadim & Le Bivic, Efflam. (2016). 
//      Reducing The Aliasing Of Nonlinear Waveshaping Using Continuous-Time Convolution. 
// Nicholas G. Horton, Thomas R. Moore. (2008). Modelling The Magnetic Pickup Of An Electric Guitar.
// Frei, Beat. Digital Sound Generation I & II, ICST Zurich University of the Arts
// Smith, J.O. Physical Audio Signal Processing,http://ccrma.stanford.edu/~jos/pasp/, online book, 2010 edition

declare options "[midi:on][nvoices:16]";
declare options "[-vec]";
declare name "Paradigma v0145";
declare version "0.1.45";
declare author "gabriel | vox angelica";

import("stdfaust.lib");

// Frequency ratios table
frtonum = waveform{1, 16, 9, 6, 5, 4, 7, 3, 8, 5, 7, 15};
frtodiv = waveform{1, 15, 8, 5, 4, 3, 5, 2, 5, 3, 4, 8};

// Impulse response matched noise seeds: Piano, Cello, Guitar
// The seeds, when synched, generate aproximate sequences of the impulse responses differentiated twice
// ( this could be further refined by giving more wight to the onsets of the IRs, or spectral matching)
seeds = waveform{560098197, 478917317, 82993751};

// MIDI 
// minimum velocity
minvelo = 1/32;
midigrp(x) = hgroup("[1]MIDI", x);
f = nentry("freq[hidden:1]", 200, 40, 2000, 0.1);
kmidi = nentry("key[hidden:1]", 69, 0, 127, 1);
bend = ba.semi2ratio(hslider("bend[hidden:1][midi:pitchwheel][style: knob]", 0, -2, 2, 0.01));
gain = nentry("gain[hidden:1]", 0.4, 0, 1, 0.01)<:*:_*(1-minvelo):_+minvelo;
master = hslider("volume[midi:ctrl 7]", 0.6, 0, 1, 0.01);
gate = button("gate[hidden:1]");

// Oscillator Parameter
oscgrp(x) = hgroup("[2]Oscillator", x);
rto1sel = oscgrp(hslider("[1]x[style:knob]", -12, -36, 36, 1));
rto2sel = oscgrp(hslider("[2]z[style:knob]", 7, -36, 36, 1));
fbka = oscgrp(hslider("[3]Feedback[style:knob]", 0, 0, 1, 0.01)<:*:*(0.5/ma.PI));
detune = oscgrp(hslider("[4]Detune[style:knob]", 0.1, 0, 0.5, 0.005)/ma.SR);
nxamnt = oscgrp(hslider("[5]Osc / Noise[style:knob]", 0.7, 0, 1, 0.005)<:*);
constnx = oscgrp(checkbox("[6]continous"));
nxselect = oscgrp(hslider("[7]NoiseColor[style:knob]", 0, 0, 2, 1));

nxseed = seeds, nxselect:rdtable;

// LFO and Envelope Parameter
lfogrp(x) = hgroup("[3]Envelope & LFO", x);
enva = (lfogrp(ba.db2linear(hslider("[1]A[style:knob]", 20, 15, 66, 1))/1000));
envd = (lfogrp(ba.db2linear(hslider("[2]D[style:knob]", 71, 26, 100, 1))/1000)*envpscal);
envs = (lfogrp(hslider("[3]S[style:knob]", 0, 0, 1, 0.01)));
envr = (lfogrp(ba.db2linear(hslider("[4]R[style:knob]", 42, 26, 100, 1))/1000)*envpscal);
lfof = lfogrp(hslider("[5]LFO Hz[style:knob]", 3.5, 0.1, 12, 0.1));
lfvibra = lfogrp(hslider("[6]Vibrato[style:knob]", 0.05, 0, 1, 0.01))<:*;

env = en.adsre(enva, envd*envpscal, envs, envr*envpscal, gate);
envlfo = en.adsre(enva, 0, 1, envr*envpscal, gate);
envg = env*gain;
envgr3 = env*(gain^(1/3));

lfosn = qsin(mphasor(lfof/ma.SR))*envlfo;

// Triangular Filter Parameter
fltgrp(x) = hgroup("[4]Filter", x);
wid = fltgrp(hslider("[1]RisingEdge[style:knob]", 1.67, 1, 2.64, 0.001))<:_, _:*:_*(-1):2^_;
widsym = fltgrp(hslider("[2]Symmetry[style:knob]", 0, 0, 1, 0.01));
fiq = fltgrp(hslider("[3]Q[style:knob]", 1.25, 0.5, 3.87, 0.01))<:*;
fiadapt = fltgrp(hslider("[4]Adaption[style:knob]", 2.5, 1, 3, 0.25));

hpoffs = fltgrp(hslider("[5]HighPass[style:knob]", -2, -2, 2, 0.03125)):2^_;
pickupdrive = fltgrp(hslider("[6]Pickup[style:knob]", -2, -2, 2, 0.03125)):2^_;

// Modulation Frequency Ratios
rto1oct = rto1sel/12:floor;
rto1semi = rto1sel+36:_%12;
rto1a = frtonum, rto1semi:rdtable;
rto1b = frtodiv, rto1semi:rdtable;
rto1 = (rto1a/rto1b)*(2^rto1oct);
rto1r = min((1/rto1), 1);

rto2oct = rto2sel/12:floor;
rto2semi = rto2sel+36:_%12;
rto2a = frtonum, rto2semi:rdtable;
rto2b = frtodiv, rto2semi:rdtable;
rto2 = (rto2a/rto2b)*(2^rto2oct);
rto2r = min((1/rto2), 1);

// retunes the oscillator if x-oscillation is below fundamental
retune = ba.if((rto1oct+rto1semi)<0, rto1, 1);

// Pitch
lg2f = ma.log2(f/440);
// slight detune per pitch
stretch = 0.003*lg2f;
// scaling per pitch
envpscal = (-1.5*lg2f):ba.db2linear;
// f with modulation and detuning
fplus = f*bend+lfosn*lfvibra*f*0.5/12*envg+stretch;

w = retune*f/ma.SR;
w2 = rto1*w;
w3 = rto2*w;
wplus = retune*fplus/ma.SR;

// Feedback scaling
fbk1 = fbka*(0.5-w)^4;
fbk2 = fbka*(0.5-w2)^4*rto1r;
fbk3 = fbka*(0.5-w3)^4*rto2r;

// Modulation Reduction Per Frequency
redux = octcurve(w);
redux1 = octcurve(rto1*w);
redux2 = octcurve(rto2*w);
modep = envgr3*redux;
modep1 = envgr3*redux1;
modep2 = envgr3*redux2;

// Oscillator
// ==========
// wraps bewtween -0.5 and 0.5
wrap(n) = n-(floor(n+0.5));
// Bhaskara I based approximate cosine curve
qsincurve(x) = 1-((x*x)<:*(1.2253517*16), (_<:*:*(-3.60562732*16)):>_);
// cosine like half circle
qsin(x) = x+(0.5):wrap<:(abs:-(0.25):qsincurve), _:ma.copysign;
// full sine wave, input -0.5...0.5
// Feedback and modulation depth reduction curves
fbcurve(x) = 1/x<:_, 1:max:ma.log2:_-6<:_, 0:max:_*(1/10);
octcurve(x) = 1/x<:_, 1:max:ma.log2:_-2<:_, 0:max:_*(1/6)<:*;
// basic phasor -0.5...0.5
mphasor(fw) = (+(fw)~(wrap));
// basic sine oscillator
oscsn(fw, off) = mphasor(fw)+off:qsin;
// oscillator with feedback and IIR feedback filter
osc1(fw, off) = ((fw), +(off):(oscsn))~(*(fbka):fi.pole(0.5):_*fbcurve(fw));

// 3D modulation 
// a point rotates around 3 axis, the differntial of the radius of x,y is then used as signal
oscy(fw, off) = (osc1(fw, off)*osc1(fw*rto2+2*detune, 0.75+off)*modep2)*modep;
oscx(fw, off) = (osc1(fw*rto1+detune, 0.25+off)*osc1(fw*rto2+2*detune, 0.25+off)*modep2)*modep1;
// 2D radius,-> differentiator since the signal is integrated later, plus (synched) noise
oscxy(fw, off) = (oscy(fw, off)<:*), (oscx(fw, off)<:*):+:sqrt<:_-_':_*(1-nxamnt)+sncnx(fw, off)*envg*nxamnt;

// synched noise waveform
// xor random, recursive if global constnx flag is 1, otherwise only nxseed + step are used as seed
xornx(step) = (*(constnx):+(nxseed+step):int<:_, (_<<13):xor<:_, (_>>17):xor<:_, (_<<5):xor:_&536870911<:_, (float:_*(1/2147483648):wrap))~_:!, _*(1/(constnx+1));
sncwin(ph) = ba.if((abs(ph)<4*w), (abs(ph)/(4*w))-0.25:qsin*(0.5)+0.5, 1);
//synched or continous noise, not alias free due to simple transition ( 8 sample cosine fade to zero )
sncnx(fw, off) = mphasor(fw):_+off:wrap<:(_<:_+0.5<:_, _+fw<:_/fw, _/fw<:(_<:_, _), _:_, floor, floor<:_, (_<:_, _), _:(_-_, xornx, xornx):(_<:_, _), _, _:route(4, 4, 1, 1, 3, 2, 2, 3, 4, 4):(1-_)*_, _*_:>_*5), sncwin:_, ba.if(constnx, 1, _):*;

// Triangle filter with changeing rising edge, relative falling edge
// =================================================================
octavesfromtop = 1/w<:_, 1:max:ma.log2;
widbrighten = octavesfromtop-4<:_, 0:max:1/(2^_);
// curve to brighten ( == reduce triangle width) low notes
widredux = octavesfromtop-4<:_, 0:max:// curve to fade brightness ( == increase width) for top notes
_*(1/6)<:_, 1:min:sqrt*widbrighten;

// diff to max. width in octaves, reduced for higher octaves
dwo = (0.25/wid):max(_, 1):ma.log2:_*widredux;

minwid = 4/(ma.SR/f);
// minimum triangle edge time
maxwid = 0.5;
// maximum triangle edge time

// scale with envelope
// 1. rising edge
wid2 = wid*(fiadapt^(dwo*(1-envg))):min(_, maxwid):max(_, minwid);
// 2. falling edge relative to rising edge
wid2e = (1/512+wid2*widsym):min(_, maxwid):max(_, minwid);
fiw = w/wid2;
//  t increment for rising edge
fiwtail = w/wid2e;
//  t increment for falling edge

fiwcompens = 0.25*wid2e/(2/512);
// gain compensation

// triangle coefficients
apg0 = fiw*fiwcompens;
apg1 = -apg0-fiwtail*fiwcompens;
apg2 = fiwtail*fiwcompens;

// integration freq. ~ 25 Hz
igpole = 1.0-25.0/ma.SR;
// resonance frequency  
resf = (fplus/(wid2+wid2e)):min(_, (0.166*ma.SR));

// additional pitch and velocity dependend 1-pole low pass and global voice level
lpfw = w+(5000/ma.SR-w)*gain*gain;
lpp = ma.E^(-2*ma.PI*lpfw);
lpa = 1.5*(1-lpp);

// Pick-up like distortion 
// =======================
// ( x-distance = 0.25 )
pickup(x) = x, // normal for in < 1.2e-4
(x, (x^2:_+0.25:_^(3/2)):/), // ILO anti aliasing:
(0.25^(3/2)/(sqrt(x*x+1)):ma.neg:_+0.25^(3/2)):// select
ba.if((_:abs:_<=1.2e-4), _, _):_*(0.25^(4/3));

// Basic synth voice, 3 phase shifted weighted copies, velocity dependend lowpass, integration
synthvox(fw, ph2, ph3, g1, g2, g3) = (oscxy(fw, 0):_*g1), (oscxy(fw, ph2):_*g2), (oscxy(fw, ph3):_*g3):>_:_*lpa:fi.pole(lpp):fi.pole(igpole);

// Sound 
// =====
process = synthvox(wplus, wid2, wid2e, apg0, apg1, apg2):fi.svf.peak(resf, fiq):fi.svf.hp(hpoffs*fplus/(wid2+wid2e):min(_, ma.SR*0.166), 0.707):_*pickupdrive:pickup*(min(1/pickupdrive, 1))<:_, _;

effect = re.dattorro_rev_default;
```


## sflooper

```faust
//--------------------------sflooper----------------------------
//
// # sflooper
//
// A simple looper that allows playback, reversing, and looping with speed control within a sound file. 
// It automatically adapts to the number of channels in the input sound file and wraps around 
// when the end of the sound file is reached. 
// The loop start and end positions, as well as the playback direction can be controlled.
// A horizontal bar graph displays the current playback position within the loop.
//
// #### Usage
//
// 
// sflooper(sound) : si.bus(outputs(sound)-2);
// 
// Where:
//
// * sound: the input sound file.
//
// Example:
//
// 
// sound = soundfile("sound[url:{'loop.wav'}]",2);
// sflooper(sound);
// 
//------------------------------------------------------------

import("stdfaust.lib");

declare name      "looper";
declare version   "1.0";
declare author    "Grame";
declare license   "BSD";
declare copyright "(c)GRAME 2025";

// Play button state is used to control loop_reader index increment and actual output signal generation.

sflooper(sf) = (0, play*loop_index):sf:!, !, attach(_, pos), si.bus(outputs(sf)-3)
    with {

        // User controls
        speed = hslider("h:Controls/[3]Speed", 1, 0.2, 5, 0.01);
        // Slider to control playback speed
        play = checkbox("h:Controls/[4]Play/Stop");
        // Checkbox to start/stop playback
        reverse = checkbox("h:Controls/[5]Reverse");
        // Checkbox to play in reverse

        // Loop start and end positions with smoothing (scaled to the sound file length) 
        loop_start = length*hslider("[1]Loop_start", 0, 0, 1, 0.01):si.smoo;
        loop_end = length*hslider("[2]Loop_end", 1, 0, 1, 0.01):si.smoo;

        // Sound file length
        length = (0, 0):sf:(_, si.block(outputs(sf)-1));

        // Current playback position within the loop
        loop_index = min_loop_pos+ma.modulo(index, max(ma.EPSILON, loop_length))
            with {

                // Minimum loop position
                min_loop_pos = min(loop_start, loop_end);

                // Loop duration
                loop_length = abs(loop_end-loop_start);

                // Playback speed with direction
                read_speed = speed*ba.if(reverse, -1, 1);

                // Index counter that tracks playback position
                index = windex
                    letrec {
                        'windex = windex+play*read_speed;
                    };
            };

        // Display playback position as a horizontal bar graph
        pos = (loop_index/length):hbargraph("[6]Position", 0, 1);
    };

declare soundfiles "https://raw.githubusercontent.com/sletz/faust-sampler/main";
sound = soundfile("sound[url:{'violon.wav'}]", 2);

process = sflooper(sound);
```


## statespace

```faust
declare name 		"statespace";
declare version 	"1.0";
declare author 		"JOS";
declare license 	"MIT";
declare copyright 	"(c) Julius O. Smith III, 2020";

//-----------------------------------------------
// General Linear State-Space Model Example
//-----------------------------------------------

import("stdfaust.lib");

p = 2;
// number of inputs
q = 3;
// number of outputs
N = 5;
// number of states

A = matrix(N, N);
// state transition matrix
B = matrix(N, p);
// input-to-states matrix
C = matrix(q, N);
// states-to-output matrix
D = matrix(q, p);
// direct-term matrix, bypassing state

// ./matrix.dsp with M and N transposed to follow convention:
matrix(M, N) = tgroup("Matrix: %M x %N", par(in, N, _)<:par(out, M, mixer(N, out)))
    with {
        fader(in) = ba.db2linear(vslider("Input %in", -10, -96, 4, 0.1));
        mixer(N, out) = hgroup("Output %out", par(in, N, *(fader(in))):>_);
    };

Bd = par(i, p, mem):B;
// input delay needed for conventional definition
vsum(N) = si.bus(2*N):>si.bus(N);
// vector sum of two N-vectors

// Illustrate nonzero initial state, following conventional definition:
impulse = 1-1';
// For zero initial state, set impulse = 0 or simplify code
x0 = par(i, N, i*impulse);
// initial state = (0,1,2,3,...,N-1)

system = si.bus(p)<:D, (Bd:vsum(N)~(A), x0:vsum(N):C):>si.bus(q);

process = system;
```


## switcher

```faust
declare name        "switcher";
declare version     "1.0";
declare author      "Grame";
declare license     "BSD";
declare copyright   "(c)GRAME 2007";

//-----------------------------------------------
// Switch between two stereo sources. 
// Useful to compare these two sources
// The parameter c\in{0,1} indicates the 
// channels to select
//-----------------------------------------------

switch(c, x0, x1, y0, y1) = sel(c, x0, y0), sel(c, x1, y1)
    with {
        sel(c, x, y) = (1-c)*x+c*y;
    };

process = switch(hslider("source 0 <-> source 1", 0, 0, 1, 1));
```


## tester

```faust
declare name      "tester";
declare version   "1.0";
declare author    "Grame";
declare license   "BSD";
declare copyright "(c)GRAME 2006";

//-----------------------------------------------
// Tester : tests louspeakers
// Send a test signal( sine, noise, pink) to one 
// of 8 loudspeakers
//-----------------------------------------------

import("stdfaust.lib");

// TODO: this should be rewritten with the pink noise function of noises.lib
pink = f:(+~g)
    with {
        f(x) = 0.04957526213389*x-0.06305581334498*x'+0.01483220320740*x'';
        g(x) = 1.80116083982126*x-0.80257737639225*x';
    };

// User interface
//----------------
vol = hslider("[2] volume [unit:dB]", -96, -96, 0, 1):ba.db2linear:si.smoo;
freq = hslider("[1] freq [unit:Hz]", 1000, 10, 20000, 1);
dest = hslider("[3] destination", 0, 0, 8, 1);

testsignal = os.osci(freq)*checkbox("sine wave")+no.noise*checkbox("white noise")+pink(no.noise)*ba.db2linear(20)*checkbox("pink noise");

process = vgroup("Audio Tester", testsignal*vol<:par(i, 8, *(dest==i)));
```


## tester2

```faust
declare name      "tester2";
declare version   "1.0";
declare author    "Grame";
declare license   "BSD";
declare copyright "(c)GRAME 2014";

//-----------------------------------------------
// Stereo Audio Tester : send a test signal (sine, 
// noise, pink) on a stereo channel
//-----------------------------------------------

import("stdfaust.lib");

pink = f:(+~g)
    with {
        f(x) = 0.04957526213389*x-0.06305581334498*x'+0.01483220320740*x'';
        g(x) = 1.80116083982126*x-0.80257737639225*x';
    };

// User interface
//----------------
transition(n) = \(old,new).(ba.if(old<new, min(old+1.0/n, new), max(old-1.0/n, new)))~_;

vol = hslider("[2] volume [unit:dB]", -96, -96, 0, 1):ba.db2linear:si.smoo;
freq = hslider("[1] freq [unit:Hz][scale:log]", 440, 40, 20000, 1);
wave = nentry("[3] signal [style:menu{'white noise':0;'pink noise':1;'sine':2}]", 0, 0, 2, 1):int;
dest = nentry("[4] channel [style:radio{'none':0;'left':1;'right':2;'both':3}]", 0, 0, 3, 1):int;

testsignal = no.noise, pink(no.noise), os.osci(freq):select3(wave);

process = vgroup("Stereo Audio Tester", testsignal*vol<:par(i, 2, *((dest&(i+1))!=0:transition(4410))));
```
