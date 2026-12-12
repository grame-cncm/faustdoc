# gameaudio


## bubble

```faust
declare name "bubble";
declare description "Production of a water drop bubble sound.";
declare license "MIT";
declare copyright "(c) 2017: Yann Orlarey, GRAME";

import("stdfaust.lib");

//---------------------------bubble--------------------------
// bubble(f0, trig) : produces a water drop bubble sound
//
// #### Usage
//
// 
// bubble(f0, trig) : _
// 
//
// Where:
//
// *  f0 : base frequency of bubble sound
// * trig: trigs the bubble sound on the rising front
//
// #### Example
//
// 
// button("drop") : bubble(600) : _
// 
//
// #### Reference:
//
// <http://www.cs.ubc.ca/~kvdoel/publications/tap05.pdf>
//------------------------------------------------------------

bubble(f0, trig) = os.osc(f)*(exp(-damp*time):si.smooth(0.99))
    with {
        damp = 0.043*f0+0.0014*f0^(3/2);
        f = f0*(1+sigma*time);
        sigma = eta*damp;
        eta = 0.075;
        time = 0:(select2(trig>trig'):+(1))~_:ba.samp2sec;
    };

process = button("drop"):bubble(hslider("v:bubble/freq", 600, 150, 2000, 1))<:dm.freeverb_demo;
```


## complex_rain

```faust
import("stdfaust.lib");

//------------------------rain_on_window--------------------
// rain_on_window : produces a sound of raindrops on a glass
//                  window, based on examples
//                          from the book "Designing Sound"
//                               by Andy Farnell
//
// #### Usage
//
// 
// rain_on_window : _
// 
//
// #### Examples
//
// 
// rain_on_window <: (_, _);
// 
//
//------------------------------------------------------------

//------------------------ambient_rain----------------------
// ambient_rain(freq) : produces a ambient rain sound,
//                         based on examples
//                         from the book "Designing Sound"
//                               by Andy Farnell
//
// #### Usage
//
// 
// ambient_rain(freq) : _
// 
//
// Where:
//
// * freq: general frequency of the raindrops, best results
//               in the range 5-50
//
// #### Examples
//
// 
// ambient_rain(10) <: (_, _);
// 
//
//------------------------------------------------------------

path(d, g, f1, f2, f1o, f2o, q, s) = (+(s):de.delay(300, ds):*(g)<:(flt(f2, f2o), flt(f1, f1o), _))~(_):(si.block(1), _, _)
    with {
        ds = ba.sec2samp(d/1000);
        flt(f, fo) = fi.resonbp(f, q, 1)*os.osc(fo);
    };

glasswindow = (reroutei:(path1, path2):rerouteo)~(_, _):(si.block(2), _)
    with {
        path1 = path(3.7, 0.61, 2007, 1994, 254, 669, 2.3);
        path2 = path(4.2, 0.61, 1986, 1969, 443, 551, 2.3);
        reroutei(i1, i2, i3) = (i3+i2, i3+i1);
        rerouteo(p1a, p1b, p2a, p2b) = (p1a, p2a, p1b+p2b);
    };

drops = out
    with {
        normcos(s) = cos(2*ma.PI*s);
        noise = no.gnoise(10):fi.resonbp(50, 1, 2):fi.lowpass(1, 500);
        right = noise*noise:*(10);
        left = (noise*80)+40:os.phasor(1):-(0.25):normcos;
        hip = fi.highpass(1, 500);
        out = left*right:max(0.35):-(0.35):*(0.5):hip:hip;
    };

rain_on_window = drops:fi.highpass(1, 9000):*(15):glasswindow;

ambient_rain(f) = drops2(f, 0.013, 0.05, 0.1)
    with {
        drops2(f, q, t, a) = no.noise:fi.resonbp(f, q, 200):aa.clip(0, 1):max(t):-(t):sq:sq:*(a):fi.highpass(1, 2000);
        sq(x) = x*x;
    };

process = rain_on_window+ambient_rain(10):sp.spat(2, 0.1, 1);
```


## door

```faust
//----------------------------door--------------------------
// door(force) : produces a creaking door sound,
//                          based on examples
//                          from the book "Designing Sound"
//                                by Andy Farnell
//
// #### Usage
//
// 
// door(force) : _
// 
//
// Where:
//
// * force: a float value between 0 and 1
//              (0.3 to 0.93 for best results)
//
// #### Examples
//
// 
// door(hslider("force", 0, 0, 0.93, 0.001)) <: _, _;
// 
//
//------------------------------------------------------------

import("stdfaust.lib");

stickslip(force) = metro:timer:*(1000):min(100):/(100):sqrt<:(+(0.1):sqrt), (vline):(*)
    with {
        swap(a, b) = (b, a);
        metro = force:ba.line(ba.sec2samp(0.1)):(step1~_);
        step1(t, s) = s<:( >(0.3)), (swap(1):(-)<:((*(60):+(3)), (*(6):*(no.noise:abs:ba.sAndH(t)))):(+)):_, (/(1000):ba.sec2samp:ba.pulse):(*);
        timer(s) = 1:ba.pulse_countup(((s:mem)==0)):/(ma.SR):ba.sAndH(s);
        vline(s) = s<:_, mem:(!=):en.ar(0, s/1000)<:(*);
    };

wood1 = _<:((fs, qs, si.bus(6)):ro.interleave(6, 3):par(i, 6, flt)), *(0.2):>_
    with {
        fs = (62.5, 125, 250, 395, 560, 790);
        qs = (1, 1, 2, 2, 3, 3);
        flt(f, q) = fi.resonbp(f, q, 1);
    };

wood2 = _<:(ds, si.bus(8)):ro.interleave(8, 2):par(i, 8, res):>fi.highpass(1, 125)
    with {
        res(b) = dfbe(b, 0.05);
        ds = (4.52, 5.06, 6.27, 8, 5.48, 7.14, 10.12, 16);
        dfbe(i, g) = ((+):de.delay(ba.sec2samp(0.1), ba.sec2samp(i/1000)))~(*(g));
    };

door(force) = stickslip(force):wood1:wood2:*(0.2);

process = door(force)<:(_, _)
    with {
        force = button("door"):ba.impulsify:en.ar(2, 1.5):*(0.61):+(0.28);
    };
```


## fire

```faust
import("stdfaust.lib");

//----------------------------fire---------------------------
// fire(is_wet) : produces burning fire sound
//
// #### Usage
//
// 
// fire(is_wet) : _
// 
//
// Where:
//
// * is_wet: a binary flag/signal adding wet wood
//             popping sound
//
// #### Example
//
// 
// checkbox("wet") : fire : _
// 
//
//------------------------------------------------------------

sq(x) = x*x;
stretch(ms) = ba.countdown(ma.SR*ms/1000): >(0);

crackle(dens, rel) = ((no.noise:fi.lowpass(3, 10000))*0.77*os.osc(50/dens)*en.arfe(0.001,
    release,
    0,
    trigger: >(0):stretch(sus))):fi.highpass(3, 1000)
    with {
        trigger = no.sparse_noise(dens):abs;
        sus = 2+(trigger:ba.latch(trigger)*8);
        release = rel+(0.3*(no.noise:abs:ba.latch(trigger)));
    };

fire(is_wet) = (is_wet*wet)+(base<:(_, fi.lowpass(3, 1000), fi.highpass(3, 10000)):>_)
    with {
        hiss = (no.noise:fi.lowpass(3, 500))/5;
        hiss2 = 0.8*(no.noise:fi.highpass(3, 3000)/8)*sq(no.lfnoise(1000));
        wet = (3*crackle(0.1, 0.05))+(2*crackle(0.2, 0.3));
        base = hiss+hiss2+(0.2*crackle(5, 0.1));
    };

process = checkbox("wet"):fire;
```


## insects

```faust
import("stdfaust.lib");

//---------------------------cricket-------------------------
// cricket(f1, f2, trig) : produces a cricket chirp,
//                         the cricket sound based on examples
//                         from the book "Designing Sound"
//                               by Andy Farnell
//
// #### Usage
//
// 
// cricket(f1, f2, trig) : _
// 
//
// Where:
//
// *  f1 : frequency of the first harmonic of the chirp
// *  f2 : frequency of the second harmonic of the chirp
// * trig: the trigger impulse
//
// #### Examples
//
// 
// ba.pulse(20000) : cricket(5134, 12342) : _
// 
// or
// 
// button("chirp") : ba.impulsify : cricket(5134, 12342, trig1) : _
// 
//
//------------------------------------------------------------

//--------------------------critters------------------------
// critters(freqs) : produces background 'critters' sound,
//                            based on examples
//                            from the book "Designing Sound"
//                                  by Andy Farnell
//
// #### Usage
//
// 
// critters(freqs) : _
// 
//
// Where:
//
// * freqs: a list with 4 frequencies
//
// #### Examples
//
// 
// critters((2012, 4, 20, 2)) : _
// 
//
//------------------------------------------------------------

//----------------------------frog--------------------------
// frog(l, f, trig) : produces a frog croaking sound,
//                             based on examples
//                             from the book "Designing Sound"
//                                   by Andy Farnell
//
// #### Usage
//
// 
// frog(l, f, trig) : _
// 
//
// Where:
//
// *  l  : length of the croak in [ms]
// *  f  : the frequency of resonance (don't go below ~300Hz)
// * trig: the trigger impulse
//
// #### Examples
//
// 
// button("croak") : ba.impulsify : frog(250, 900) : _
// 
//
//------------------------------------------------------------

wrap(s) = s-int(s);
normsin(s) = sin(2*ma.PI*s);
normcos(s) = cos(2*ma.PI*s);
phasor(f) = os.phasor(1, f);
stretch(ms) = ba.countdown(ma.SR*ms/1000): >(0);
pulsetrain(ms, n, trig) = (trig:stretch(ms*n))*ba.pulse(ma.SR*ms/1000);

cricket(f1, f2, trig) = s1:*(44)<:((aa.clip(0, 1.0):wrap), (aa.clip(1.0, 4.0):wrap)):>(+):normsin:aa.clip(0.0, 1.0):*(s2):*(0.3):*(e)
    with {
        f = 0.8;
        sig = phasor(f);
        phase = sig:ba.sAndH(trig);
        s1 = wrap(sig+(1-phase));
        s2 = os.osc(f1)+os.osc(f2):*(no.lfnoise(500));
        e = trig:stretch(1000/f);
    };

water = no.noise:abs:ba.sAndH(no.sparse_noise(250):abs: >(0)):*(1200):+(400):os.osc:fi.resonhp(850, 15, 1):*(0.008);

hum = no.noise:fi.resonlp(800, 1, 0.08);

critters(freqs) = freqs:prod(i, ba.count(freqs), phasor:normcos):>fi.resonhp(20, 1, 1):*(os.osc(0.01)):*(0.025);

frog(l, f, trig) = out
    with {
        sq(x) = x*x;
        src = en.asr(0.0, 1.0, l/1000, trig);
        ch1 = 1.0/(src:max(0.5):*(-1.0):+(ch2):*(3):sq:*(2):-(1):wrap*(122):sq:+(1));
        ch2 = src:min(0.5);
        ch3 = (1-src)<:((max(0.9):*(-1)), min(0.5)):>*(3)<:((*(40):+(f)), (*(90):+(2*f)), (*(240):+(3*f)));
        out = ch3:vcf(ch1, 5), vcf(ch1, 4), vcf(ch1, 3):(*(0.45), _, *(0.45)):>fi.resonhp(10, 1, 1):*(0.5);
        vcf(s, res, f) = s:fi.resonbp(f, res, 1):fi.resonlp(1400, 1, 1);
    };

process = insects, background:ro.interleave(2, 2):par(i, 2, sum(j, 2, _))
    with {
        N = ba.count(channels);
        trig_data = ((0.1, 500, 5), (0.15, 300, 3), (0.05, 250, 6), (0.0921, 320, 4), (0.093, 250, 3), (0.09, 300, 2), (0.087, 150, 5));
        channels = (cricket(5134, 12342), cricket(3134, 8342), cricket(8134, 15342), cricket(6134, 1842), frog(250, 900), frog(400, 600), frog(200, 800));
        spat(rng1, rng2, trig) = sp.spat(2, r, d)
            with {
                r = rng1:abs:ba.sAndH(trig);
                d = rng2:abs:ba.sAndH(trig);
            };
        trig(f, ms, n) = no.sparse_noise(f):abs: >(0)<:(_, pulsetrain(ms, n));
        trigsm = trig_data:par(i, N, trig):ro.interleave(2, N);
        btrigs = trigsm:(si.bus(N), si.block(N));
        trigs = trigsm:(si.block(N), si.bus(N));
        spats = (no.multinoise(2*N), btrigs, (trigs:channels)):ro.interleave(N, 4):par(i, N, spat);
        insects = spats:ro.interleave(2, N):par(i, 2, sum(j, N, _));
        background = water+hum+critters((2012, 4, 20, 2))+critters((2134, 4.279, 20.4, 15.5)):*(0.4)<:(_, _);
    };
```


## rain

```faust
//----------------------rain--------------------------
// A very simple rain simulator
//
// #### Usage
//
// 
//  rain(d,l) : _,_
// 
//
// Where:
//
// * d: is the density of the rain: between 0 and 1
// * l: is the level (volume) of the rain: between 0 and 1
//
//----------------------------------------------------------

import("stdfaust.lib");

rain(density, level) = no.multinoise(2):par(i, 2, drop):par(i, 2, *(level))
    with {
        drop = _<:@(1), (abs<density):*;
    };

process = rain(hslider("v:rain/density", 300, 0, 1000, 1)/1000,
    hslider("v:rain/volume", 0.5, 0, 1, 0.01));
```


## thunder

```faust
import("stdfaust.lib");

//---------------------------thunder------------------------
// thunder(trig) : produces a rumbling thunder,
//                         based on examples
//                         from the book "Designing Sound"
//                               by Andy Farnell
//
// #### Usage
//
// 
// thunder(trig) : _
// 
//
// Where:
//
// * trig: the trigger impulse
//
// #### Examples
//
// 
// button("rumble") : ba.impulsify : thunder;
// 
//
//------------------------------------------------------------

N = 6;
TM = 100;

strike(t, v) = t:e:*(no.noise)<:(fi.resonbp(f1, 3, 1), fi.resonbp(f2, 3, 1)):>(_)
    with {
        vh = ba.sAndH(t, v);
        f1 = vh*1200+100;
        f2 = f1*0.5;
        a = 1-vh+0.4:pow(5):*(200);
        e = en.ar(0, a/1000);
    };

delay(t, d) = a:edge
    with {
        dd = d:ba.sAndH(t);
        a = en.ar(dd/1000, 0, t);
        edge(s) = (s'!=0)&(s==0);
    };

integ_with_reset(s) = +(s)~(b)
    with {
        b(s) = ba.if(s<TM, s, 0);
    };

trig_and_delay(t, r) = s, d
    with {
        d = t*(r/25):integ_with_reset;
        s = ba.if(d<TM, t, 0);
    };

strikepattern(t) = out:(_, scale)
    with {
        rnd = round(abs(no.noise)*(TM-1));
        rnd_out(t) = rnd:ba.sAndH(t);
        out = t:((+)<:(_, rnd_out):trig_and_delay)~(delay);
        scale(x) = (TM-x)/TM;
    };

multistrike(t) = out:*(0.5)
    with {
        pat = t:strikepattern;
        fst(a, b) = a;
        snd(a, b) = b;
        strksv = pat:snd<:si.bus(N);
        sel = pat:fst:ba.selectoutn(N, pat:fst:ba.pulse_countup_loop(N-1, 1));
        out = sel, strksv:ro.interleave(N, 2):par(i, N, strike):>(_);
    };

black_noise(t) = e:*(a):*(0.2)
    with {
        lpf = fi.resonlp(80, 1, 1);
        a = no.noise:lpf:lpf:fi.resonhp(10, 1, 1):*(12):aa.clip(-1, 1):lpf:lpf;
        e = en.ar(3, 10, delay(t, 1000));
    };

echos(t) = out
    with {
        trig = delay(t, 200);
        e1 = en.ar(0, 0.6, trig);
        e2 = en.ar(0, 1.5, trig);
        s1 = e1*30+3;
        out = no.noise:fi.resonlp(s1, 1, 1):*(80):*(no.noise):aa.clip(-1, 1):fi.resonbp(333, 4, 1):*(e2):*(0.9);
    };

thunder(trig) = multistrike(trig), black_noise(trig), echos(trig):>(_);

process = button("rumble"):ba.impulsify:thunder<:(_, _);
```


## wind

```faust
//----------------------wind--------------------------
// A very simple wind simulator, based on a filtered white noise
//
// #### Usage
//
// 
//  wind(f) : _
// 
//
// Where:
//
// * f: is the force of the wind: between 0 and 1
//
//----------------------------------------------------------

import("stdfaust.lib");

wind(force) = no.multinoise(2):par(i, 2, ve.moog_vcf_2bn(force, freq)):par(i, 2, *(force))
    with {
        freq = (force*87)+1:ba.pianokey2hz;
    };

process = wind(hslider("v:wind/force", 0.66, 0, 1, 0.01):si.smooth(0.997));
```


## windchimes

```faust
import("stdfaust.lib");

//-------------------------windchimes-----------------------
// windchimes(wind) : simulates five windchimes in the wind
//
// #### Usage
//
// 
// windchimes(wind) : _
// 
//
// Where:
//
// * wind: the wind strength in the range 0-2
//
// #### Examples
//
// 
// windchimes(wind) <: (_, _);
// 
//
//------------------------------------------------------------

N = 5;

delay(t, d) = a:edge
    with {
        dd = d:ba.sAndH(t);
        a = en.ar(dd/1000, 0, t);
        edge(s) = (s'!=0)&(s==0);
    };

rnd_trig = out
    with {
        rnd_ms(t) = no.noise:+(1):/(2):*(20):+(30):ba.sAndH(t);
        kick = 1-(1:mem);
        out = (+(kick)<:(_, rnd_ms):delay)~(_);
    };

state(n, p, t) = ba.if(r<=(p/2), s_up(n), ba.if(r<=p, s_down(n), 0))
    with {
        r = no.noise:abs:ba.sAndH(t);
        s_down(n) = ba.if(n==1, N, n-1);
        s_up(n) = ba.if(n==N, 1, n+1);
    };

state0(p, t) = ba.if(r<=p, round((r/p)*(N-1))+1, 0)
    with {
        r = no.noise:abs:ba.sAndH(t);
    };

model(p, t) = states~(mem)
    with {
        trigbus(j) = t:ba.selectoutn(N+1, j);
        prob = p:ba.sAndH(t)<:si.bus(N+1);
        latched(j) = j:ba.sAndH(t);
        states(j) = (prob, trigbus(latched(j))):ro.interleave((N+1), 2):state0, par(i, N, state(i+1)):ba.selectn(N+1, latched(j));
    };

energy(w) = En~(mem)
    with {
        Rdec = 0.99997;
        ts = 1/ma.SR;
        dn = ts*w;
        En(ep) = Rdec*(dn+ep);
    };

hit_prob(e) = 1.0/(1+(99*exp(-2*e)));

burst(e, t) = no.noise:*(env)
    with {
        es = e:ba.sAndH(t);
        env = pow(0.97, 1000*(1-en.ar(0.0, 0.02, t)))*a;
        a = sqrt(es+0.1);
    };

tube(fs, e, t) = burst(e, t)<:fs:>_;

tube1 = tube((fi.iir((0.004528016647259483, 0.0, -0.004528016647259483), (-1.9991578581495515, 0.9999856089467211)), fi.iir((0.028540057030698885, 0.0, -0.028540057030698885), (-1.9939523343007244, 0.9999177681993272)), fi.iir((0.290932916859811, 0.0, -0.290932916859811), (-1.9784354709624337, 0.999712218280481)), fi.iir((0.0062308445773086975, 0.0, -0.0062308445773086975), (-1.9462261852132052, 0.9994245193792802)), fi.iir((0.017763702884906595, 0.0, -0.017763702884906595), (-1.8915978844912849, 0.9988493699365051))));

tube2 = tube((fi.iir((0.0050634577165950085, 0.0, -0.0050634577165950085), (-1.998950465658379, 0.9999856089467211)), fi.iir((0.031791650109211915, 0.0, -0.031791650109211915), (-1.9925129392788863, 0.9999177681993272)), fi.iir((0.3229546018475371, 0.0, -0.3229546018475371), (-1.9734612234415767, 0.999712218280481)), fi.iir((0.006884051095076797, 0.0, -0.006884051095076797), (-1.9342904838598312, 0.9994245193792802)), fi.iir((0.01951809943698988, 0.0, -0.01951809943698988), (-1.868596773968664, 0.9988493699365051))));

tube3 = tube((fi.iir((0.0060538644527733665, 0.0, -0.0060538644527733665), (-1.9985057518687033, 0.9999856089467211)), fi.iir((0.03780568150590768, 0.0, -0.03780568150590768), (-1.9894383400427211, 0.9999177681993272)), fi.iir((0.38118631352242155, 0.0, -0.38118631352242155), (-1.9630450505565107, 0.999712218280481)), fi.iir((0.00810371600245871, 0.0, -0.00810371600245871), (-1.908572035471357, 0.9994245193792802)), fi.iir((0.02287443857794636, 0.0, -0.02287443857794636), (-1.8175561022180358, 0.9988493699365051))));

tube4 = tube((fi.iir((0.006829963406716232, 0.0, -0.006829963406716232), (-1.998101807980611, 0.9999856089467211)), fi.iir((0.042285628336654155, 0.0, -0.042285628336654155), (-1.9867988979110907, 0.9999177681993272)), fi.iir((0.4242091090450038, 0.0, -0.4242091090450038), (-1.9541994546750083, 0.999712218280481)), fi.iir((0.008998045088023305, 0.0, -0.008998045088023305), (-1.8867845176260951, 0.9994245193792802)), fi.iir((0.025301978185301294, 0.0, -0.025301978185301294), (-1.7745042678183585, 0.9988493699365051))));

tube5 = tube((fi.iir((0.0075400413038973855, 0.0, -0.0075400413038973855), (-1.9976895105377712, 0.9999856089467211)), fi.iir((0.04670647689695959, 0.0, -0.04670647689695959), (-1.9839007786365699, 0.9999177681993272)), fi.iir((0.46534722669369927, 0.0, -0.46534722669369927), (-1.9448138307342515, 0.999712218280481)), fi.iir((0.009847739572905198, 0.0, -0.009847739572905198), (-1.863700481873562, 0.9994245193792802)), fi.iir((0.027578232028705636, 0.0, -0.027578232028705636), (-1.7290749312918612, 0.9988493699365051))));

windchimes(wind) = sel
    with {
        en = energy(wind):hbargraph("v:wind chimes/energy", 0, 1.5);
        prob = hit_prob(en):hbargraph("v:wind chimes/hit probability", 0, 1.0);
        state = model(prob, rnd_trig);
        hit_trig = state!=state';
        tubes = tube1(en, hit_trig);
        sel = hit_trig:ba.selectoutn(N+1, state):(si.block(1), si.bus(N)):(tube1(en), tube2(en), tube3(en), tube4(en), tube5(en)):>*(0.25);
    };

process = windchimes(wind)<:(_, _)
    with {
        wind = hslider("v:wind chimes/wind", 0.0, 0, 2, 0.01);
    };
```
