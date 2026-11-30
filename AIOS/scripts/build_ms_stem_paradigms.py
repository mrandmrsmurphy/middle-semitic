#!/usr/bin/env python3 -I
"""Build the full seven-stem paradigm (14 tables) for a strong triliteral verb: MOCKUP for ܟܬܒ.

Usage (from the vault root): python3 -I AIOS/scripts/build_ms_stem_paradigms.py Lexicon ܟܬܒ

Stem templates (user rulings, 2026-10-30), radicals 1 2 3:
  G  1a2a3 katab      Gp 1û2a3 kûtab
  D  1î22a3 kîttab    Dp 1û22a3 kûttab       (î first: the D-stem shows in the abjad even without a shadda)
  C  š-1 2a3 šaktab   Cp šû-1 2a3 šûktab     (š- prefix, old-school Proto-Semitic / Akkadian)
  tD ti-1î22a3 tikîttab                       (the reflexive of D, like Arabic stem V; ti- on the D stem, spelled with just ܬ)
Non-past = prefix + stem: ya- ta- ʾa- na-. The passive û follows the FIRST CONSONANT OF THE FORM:
in the non-past it replaces the prefix vowel (yûktab, yûkîttab, yûšaktab). Participle = ma- + the
non-past stem, infinitive = la- + it; in the passives the second vowel of the form becomes û
(maktûb-, makûttab-, mašûktab-). The imperative is the non-past stem alone (G with a schwa).
Only G and Gp drop the stem vowel before the plural -û (katbû); the other stems cannot (it would
make an onset cluster). Roots: strong, and I-aleph (ʾ-k-l): the root aleph fuses with a preceding
a when a consonant follows it (yaʾkal -> yâkal, šaʾkal -> šâkal), and word-initially before a
(ʾakal -> âkal); after û, î or i it stays a glottal stop (ʾûkal, yûʾkal, ʾîkkal, tiʾîkkal).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms_frontmatter

ROM = {'ܐ': 'ʾ', 'ܒ': 'b', 'ܓ': 'g', 'ܕ': 'd', 'ܗ': 'h', 'ܘ': 'w', 'ܙ': 'z', 'ܚ': 'ḥ', 'ܛ': 'ṭ', 'ܝ': 'y',
       'ܟ': 'k', 'ܠ': 'l', 'ܡ': 'm', 'ܢ': 'n', 'ܣ': 's', 'ܥ': 'ʿ', 'ܦ': 'p', 'ܨ': 'ṣ', 'ܩ': 'q', 'ܪ': 'r',
       'ܫ': 'š', 'ܬ': 't'}
A_UP, A_DN, I_UP, I_DN, U_UP, U_DN, SHADDA = 'ܰ', 'ܱ', 'ܺ', 'ܻ', 'ܽ', 'ܾ', 'ّ'
BELOW = {'ܬ'}

# token kinds: a short a | A stressed a | i long î | I short i | u û | e schwa | aa â | a letter | ('g', letter) geminate
def render(tokens):
    voc = rom = plain = ''
    prev = ''
    after_vowel = False
    for t in tokens:
        if not (isinstance(t, tuple) and t[0] == 'L'):
            after_vowel = isinstance(t, str) and t not in ROM or isinstance(t, tuple) and t[0] == 'X'
        if isinstance(t, tuple) and t[0] == 'L':  # a root ܒ / ܦ that is spirant (v, f) after a vowel and a stop after a consonant: ('L', letter, rom)
            voc += t[1]; rom += t[2] if after_vowel else ROM[t[1]]; plain += t[1]; prev = t[1]; after_vowel = False; continue
        if isinstance(t, tuple) and t[0] == 'X':  # hollow-root vowel of the G stem: ('X', romanization, letter)
            rom += t[1]; plain += t[2]; voc += t[2]; prev = t[2]; continue
        if isinstance(t, tuple) and t[0] == 'R':  # root-initial aleph, consonantal
            voc += t[1]; rom += 'ʾ'; plain += t[1]; prev = t[1]; continue
        if isinstance(t, tuple):  # geminate
            voc += t[1] + SHADDA; rom += ROM[t[1]] * 2; plain += t[1]; prev = t[1]; continue
        if t == 'aaR':  # fused root aleph + a: â (the plain spelling keeps the aleph, unless a prefix aleph is there)
            below = prev in BELOW
            voc += (A_DN if below else A_UP) + 'ܐ'; rom += 'â'
            plain += '' if prev == 'ܐ' else 'ܐ'; continue
        if t in ROM:
            voc += t; rom += ROM[t]; plain += t; prev = t; continue
        below = prev in BELOW
        if t == 'a':  voc += A_DN if below else A_UP; rom += 'a'
        elif t == 'A': voc += A_DN; rom += 'a'
        elif t == 'i': voc += (I_DN if below else I_UP) + 'ܝ'; rom += 'î'; plain += 'ܝ'
        elif t == 'I': voc += I_DN if below else I_UP; rom += 'i'
        elif t == 'u': voc += (U_DN if below and voc != 'ܬ' else U_UP) + 'ܘ'; rom += 'û'; plain += 'ܘ'
        elif t == 'aa': voc += (A_DN if below else A_UP) + 'ܐ'; rom += 'â'; plain += 'ܐ'
        elif t == 'e': rom += 'ə'
        else: raise ValueError(t)
    return voc, rom, plain


VOCAL = True
HOLLOW = False
IIIY = False  # III-yod / III-aleph root: the final y or ʾ contracts with the preceding a (see ap)
IIIC = ''
HOLLOW_V = None  # the G-stem vowel of a hollow root, read from the page's Latin row (ô, ê or û)


def ap(stem, suf):
    """Attach a suffix to a stem. For a III-yod root the final vowel + y contracts to ê before a
    consonant-initial ending and before -at; the y is a consonant before the plural -û (banyû) and
    the 2f/plural endings keep their letters in the spelling although they are not pronounced.
    III-aleph keeps the glottal stop after stative î."""
    if not IIIY or (IIIC == 'ܐ' and stem[-2] == 'i'):
        return list(stem) + list(suf)
    E, silent = ('X', {'ܝ': 'ê', 'ܐ': 'â', 'ܘ': 'ô'}[IIIC], IIIC), lambda c: ('X', '', c)
    lengthened = stem[-2] == 'aa'  # a guttural-compensated D-type stem keeps its aleph in the spelling
    b = list(stem[:-2]) + ([silent('ܐ')] if lengthened else [])
    if suf == ['u']:                     # 3pl past
        return list(stem) + ['u'] if lengthened else b + [IIIC, 'u']
    if suf == ['a', 'ܬ']:                # 3f past: banay + at -> banêt (the first vowel wins)
        return b + [E, 'ܬ']
    if suf == ['i']:                     # 2f non-past, 2f imperative
        return b + [E, silent('ܝ')]
    if suf == ['u', 'ܢ']:                # plural non-past: -ûn contracts to -ên, the waw is kept in the spelling
        return b + [E, silent('ܘ'), 'ܢ']
    return b + [E] + list(suf)           # no ending, -at, and the consonant-initial endings

def fuse(tokens):
    """Fuse a root-initial aleph with a preceding (or following, word-initially) a."""
    out, i, n = [], 0, len(tokens)
    isc = lambda x: isinstance(x, str) and x in ROM or isinstance(x, tuple) and x[0] in ('g', 'L')
    R = ('R', 'ܐ')
    while i < n:
        t = tokens[i]
        if t in ('a', 'A') and i + 2 < n + 1 and i + 1 < n and tokens[i + 1] == R and i + 2 < n and isc(tokens[i + 2]):
            out.append('aaR'); i += 2; continue
        if t in ('a', 'A') and i + 2 < n and tokens[i + 1] in ('ܘ', 'ܝ') and isc(tokens[i + 2]):
            w = tokens[i + 1]  # aw -> ô (absolute) and ay -> ê before a consonant: yawlad -> yôlad, yaynaq -> yênaq
            out.append(('X', 'ô' if w == 'ܘ' else 'ê', w)); i += 2; continue
        if i == 0 and t == R and i + 1 < n and tokens[i + 1] in ('a', 'A'):
            out.append('aaR'); i += 2; continue
        out.append(t); i += 1
    return out


def cell(tokens):
    v, r, p = render(fuse(tokens))
    return f"{v} *{r}* {p}" if VOCAL else f"*{r}* {p}"


def stems(c1, c2, c3, c2t=None, c3t=None, stative=False):
    c2t = c2t or c2; c3t = c3t or c3
    C2, C3 = c2, c3  # letters for the class tests; c2t / c3t are the tokens used in the forms
    S = 'ܫ'
    g2 = ('g', c2)
    if c2 in 'ܘܝ':  # hollow root: the G stem has a contracted vowel; the derived stems treat the middle radical as a consonant
        X = ('X', HOLLOW_V or ('ô' if c2 == 'ܘ' else 'ê'), c2)
        hollow = {'G': dict(past=[c1, X, c3], non=[c1, X, c3], pre='a'),
                  'Gp': dict(past=[c1, 'u', c3], non=[c1, X, c3], pre='u')}
    else:
        hollow = {}
    G2 = 'aa' if c2 in 'ܥܚܗ' else None  # gutturals cannot be geminated: compensatory lengthening of the next vowel
    d = {
        'G':  dict(past=[c1, 'a', c2t, 'A', c3t], past_pl=[c1, 'a', c2t, c3t], non=[c1, c2t, 'A', c3t], pre='a'),
        'Gp': dict(past=[c1, 'u', c2t, 'A', c3t], past_pl=[c1, 'u', c2t, c3t], non=[c1, c2t, 'A', c3t], pre='u'),
        'D':  dict(past=[c1, 'i', g2, 'A', c3t], non=[c1, 'i', g2, 'A', c3t], pre='a'),
        'Dp': dict(past=[c1, 'u', g2, 'A', c3t], non=[c1, 'i', g2, 'A', c3t], pre='u'),
        'C':  dict(past=[S, 'a', c1, c2t, 'A', c3t], non=[S, 'a', c1, c2t, 'A', c3t], pre='a'),
        'Cp': dict(past=[S, 'u', c1, c2t, 'A', c3t], non=[S, 'a', c1, c2t, 'A', c3t], pre='u'),
        'tD': dict(past=['ܬ', 'I', c1, 'i', g2, 'A', c3t], non=['ܬ', 'I', c1, 'i', g2, 'A', c3t], pre='a'),
    }
    d.update(hollow)
    if stative:  # stative G: the î is the second vowel of the stem in the past and non-past (qadîs, yaqdîs); no passive
        d['G'] = dict(past=[c1, 'a', c2t, 'i', c3t], non=[c1, c2t, 'i', c3t], pre='a')
    if G2:
        for k in ('D', 'Dp', 'tD'):
            for key in ('past', 'non'):
                t = d[k][key]; i = t.index(g2); t[i:i + 2] = [c2t, G2]
    return d


def second_vowel_to_u(tokens):
    out = list(tokens)
    for k, t in enumerate(out):
        if t in ('a', 'A', 'i') or isinstance(t, tuple) and t[0] == 'X':
            out[k] = 'u'; break
    return out


def tables(name, d):
    plural_stem = d.get('past_pl', d['past'])
    pa = d['past']
    P = {'3m': ap(pa, []), '3f': ap(pa, ['a', 'ܬ']), '3p': ap(pa, ['u']) if IIIY else plural_stem + ['u'],
         '2m': ap(pa, ['ܬ', 'aa']), '2f': ap(pa, ['ܬ', 'i']), '2p': ap(pa, ['ܬ', 'u', 'ܡ']),
         '1s': ap(pa, ['ܬ', 'u']), '1p': ap(pa, ['ܢ', 'aa'])}
    t = ["#### Past\n", "| | singular | plural |", "| --- | --- | --- |"]
    t.append(f"| 3m | {cell(P['3m'])} | {cell(P['3p'])} |")
    t.append(f"| 3f | {cell(P['3f'])} | {cell(P['3p'])} |")
    t.append(f"| 2m | {cell(P['2m'])} | {cell(P['2p'])} |")
    t.append(f"| 2f | {cell(P['2f'])} | {cell(P['2p'])} |")
    t.append(f"| 1c | {cell(P['1s'])} | {cell(P['1p'])} |\n")
    pv = d['pre']
    def N(pc, suf=()):
        return ap([pc, pv] + d['non'], suf)
    t += ["#### Non-past\n", "| | singular | plural |", "| --- | --- | --- |"]
    t.append(f"| 3m | {cell(N('ܝ'))} | {cell(N('ܝ', ['u', 'ܢ']))} |")
    t.append(f"| 3f | {cell(N('ܬ'))} | {cell(N('ܝ', ['u', 'ܢ']))} |")
    t.append(f"| 2m | {cell(N('ܬ'))} | {cell(N('ܬ', ['ܢ', 'aa']))} |")
    t.append(f"| 2f | {cell(N('ܬ', ['i']))} | {cell(N('ܬ', ['ܢ', 'aa']))} |")
    t.append(f"| 1c | {cell(N('ܐ'))} | {cell(N('ܢ'))} |\n")
    # other forms
    passive = name in ('Gp', 'Dp', 'Cp')
    base = d['non']
    part = ['ܡ', 'a'] + (second_vowel_to_u(base) if passive else ap(base, []))
    inf = ['ܠ', 'a'] + (second_vowel_to_u(base) if passive else ap(base, []))
    pr = lambda x: render(fuse(x))[1:]
    t.append("**Other forms.** " +
             f"Participle *{pr(part)[0]}-* {pr(part)[1]}; infinitive *{pr(inf)[0]}* {pr(inf)[1]}" +
             ("" if passive else "; imperative " + imperative(name, d, pr)) + ".\n")
    return '\n'.join(t)


def imperative(name, d, pr):
    base = list(d['non'])
    if name == 'G' and isinstance(base[0], str) and base[0] in 'ܘܝ': base = [('X', 'ô' if base[0] == 'ܘ' else 'ê', base[0])] + base[1:]  # I-waw/I-yod: yôlad minus its prefix: ôlad
    elif name == 'G' and not HOLLOW: base = ([base[0], 'a'] if base[0] == ('R', 'ܐ') else [base[0], 'e']) + base[1:]
    m = pr(ap(base, [])); f = pr(ap(base, ['i'])); pl = pr(ap(base, ['ܢ', 'aa']))
    return f"m *{m[0]}!* {m[1]}!, f *{f[0]}!* {f[1]}!, pl *{pl[0]}!* {pl[1]}!"


LABEL = {'G': 'G stem', 'Gp': 'Gp stem (G passive)', 'D': 'D stem', 'Dp': 'Dp stem (D passive)',
         'C': 'C stem (causative)', 'Cp': 'Cp stem (C passive)', 'tD': 'tD stem (reflexive of D)'}
# word -> stem -> meaning
MEANING = {
    'ܚܠܥ': {'G': 'to take off something worn'},
    'ܫܢܐ': {'G': 'to hate'},
    'ܚܛܐ': {'G': 'to sin, to commit a moral wrong'},
    'ܦܣܥ': {'G': 'to transgress, to rebel against an authority'},
    'ܐܫܝܡ': {'G': 'to be guilty, to bear culpability'},
    'ܩܢܝܐ': {'G': 'to be jealous, to be zealous for exclusive loyalty'},
           'ܪܘܛ': {'G': 'to run on foot'},
           'ܒܟܝ 2': {'G': 'to cry, to weep', 'C': 'to make someone cry'},
           'ܘܩܕ': {'G': 'to burn, to be on fire', 'C': 'to kindle, to set alight'},
           'ܘܗܒ': {'G': 'to give', 'Gp': 'passive of G: to be given'},
           'ܡܪܝܪ': {'G': 'to be bitter'},
           'ܒܥܝܕ': {'G': 'to be far, to be distant'},
           'ܢܫܟ': {'G': 'to bite', 'Gp': 'passive of G: to be bitten'},
           'ܣܬܝ': {'G': 'to drink', 'Gp': 'passive of G: to be drunk (of a liquid)'},
           'ܟܬܒ': {'G': 'to write', 'Gp': 'passive of G: to be written',
                   'D': 'to inscribe', 'Dp': 'passive of D: to be inscribed',
                   'C': 'to dictate', 'Cp': 'passive of C: to be dictated',
                   'tD': 'to correspond: they corresponded, they exchanged letters (assumes a plural subject)'},
           'ܩܕܝܣ': {'G': 'to be holy', 'D': 'to sanctify, to make holy', 'Dp': 'passive of D: to be sanctified',
                   'C': 'to consecrate, to dedicate', 'Cp': 'passive of C: to be consecrated, to be dedicated',
                   'tD': 'to be hallowed, to sanctify oneself'},
           'ܒܪܝܪ': {'G': 'to be pious, to be righteous', 'D': 'to purify, to make righteous', 'Dp': 'passive of D: to be purified',
                   'C': 'to treat dutifully, to honor', 'Cp': 'passive of C: to be treated dutifully, to be honored',
                   'tD': 'to be purified, to prove oneself pious'},
           'ܚܣܝܢ': {'G': 'to be good, to be handsome', 'D': 'to beautify, to improve', 'Dp': 'passive of D: to be beautified, to be improved',
                   'C': 'to do well by, to treat well', 'Cp': 'passive of C: to be treated well',
                   'tD': 'to improve, to become better'},
           'ܚܡܝܨ': {'G': 'to be sour', 'D': 'to make sour, to acidify', 'Dp': 'passive of D: to be made sour',
                   'tD': 'to go sour, to become embittered'},
           'ܚܪܝܡ': {'G': 'to be forbidden, to be sacred', 'D': 'to forbid, to declare sacred or taboo', 'Dp': 'passive of D: to be forbidden, to be declared taboo',
                   'C': 'to excommunicate, to confiscate, to boycott', 'Cp': 'passive of C: to be excommunicated, to be boycotted',
                   'tD': 'to become taboo, to be held sacred'},
           'ܡܬܝܩ': {'G': 'to be sweet, to be delicious', 'D': 'to sweeten', 'Dp': 'passive of D: to be sweetened',
                   'C': 'to make delicious', 'Cp': 'passive of C: to be made delicious',
                   'tD': 'to become sweet, to sweeten up'},
           'ܣܠܝܡ': {'G': 'to be at peace, to be safe', 'D': 'to deliver, to hand over, to greet', 'Dp': 'passive of D: to be delivered, to be handed over',
                   'C': 'to submit, to complete', 'Cp': 'passive of C: to be completed',
                   'tD': 'to receive, to be fulfilled'},
           'ܣܡܝܢ': {'G': 'to be fat', 'D': 'to fatten, to make plump', 'Dp': 'passive of D: to be fattened',
                   'C': 'to fatten up, to enrich', 'Cp': 'passive of C: to be fattened up',
                   'tD': 'to put on weight, to grow fat'},
           'ܨܥܝܪ': {'G': 'to be small, to be young', 'D': 'to diminish, to make smaller, to make diminutive', 'Dp': 'passive of D: to be diminished',
                   'C': 'to belittle, to consider small', 'Cp': 'passive of C: to be belittled',
                   'tD': 'to make oneself small, to become small'},
           'ܒܗܝܡ': {'G': 'to be confused, to be murky', 'D': 'to muddle, to obscure thoroughly', 'Dp': 'passive of D: to be muddled',
                   'C': 'to confuse, to make obscure or ambiguous, to conceal', 'Cp': 'passive of C: to be made obscure, to be concealed',
                   'tD': 'to become confused, to be perplexed'},
           'ܐܬܝ': {'G': 'to come', 'C': 'to bring', 'Cp': 'passive of C: to be brought'},
           'ܡܠܟ': {'G': 'to reign, to rule over (x)', 'Gp': 'passive of G: to be ruled over',
                   'C': 'to enthrone', 'Cp': 'passive of C: to be enthroned'},
           'ܐܟܠ': {'G': 'to eat', 'Gp': 'passive of G: to be eaten',
                   'D': 'to devour, to wolf', 'Dp': 'passive of D: to be devoured',
                   'C': 'to feed', 'Cp': 'passive of C: to be fed',
                   'tD': 'to be eaten away, to become corroded'},
           'ܒܝܬ': {'G': 'to overnight, to stay one night at', 'Gp': 'passive of G: to be stayed at overnight',
                   'D': 'to lodge at, to stay repeated nights at', 'Dp': 'passive of D: to be lodged at',
                   'C': 'to host, to provide overnight lodging for', 'Cp': 'passive of C: to be hosted',
                   'tD': 'to come to have a home, to find lodging'},
           'ܩܘܡ': {'G': 'to arise, to stand', 'Gp': 'passive of G: to be stood up',
                   'D': 'to straighten, to set right', 'Dp': 'passive of D: to be straightened',
                   'C': 'to establish', 'Cp': 'passive of C: to be established',
                   'tD': 'to become straight'},
           'ܐܣܪ': {'G': 'to bind, to imprison', 'Gp': 'passive of G: to be bound, to be imprisoned',
                   'D': 'to shackle, to bind fast', 'Dp': 'passive of D: to be shackled',
                   'C': 'to have (someone) imprisoned', 'Cp': 'passive of C: to be put in prison',
                   'tD': 'to bind oneself, to be under obligation'},
           'ܐܚܙ': {'G': 'to take, to seize', 'Gp': 'passive of G: to be taken, to be seized',
                   'D': 'to grasp firmly, to hold fast', 'Dp': 'passive of D: to be held fast',
                   'tD': 'to hold on to, to cling'},
           'ܒܕܐ': {'G': 'to invent, to originate', 'Gp': 'passive of G: to be invented',
                   'D': 'to innovate, to devise anew', 'Dp': 'passive of D: to be innovated',
                   'C': 'to bring into being, to initiate', 'Cp': 'passive of C: to be initiated',
                   'tD': 'to arise, to come into being'},
           'ܒܛܠ': {'G': 'to become void, to cease', 'D': 'to nullify, to cancel', 'Dp': 'passive of D: to be nullified',
                   'C': 'to annul, to render void', 'Cp': 'passive of C: to be annulled',
                   'tD': 'to be annulled, to lapse'},
           'ܒܢܝ': {'G': 'to build', 'Gp': 'passive of G: to be built',
                   'C': 'to have (something) built, to commission', 'Cp': 'passive of C: to be commissioned',
                   'tD': 'to be built up, to take shape'},
           'ܒܣܠ': {'G': 'to cook',
                   'Gp': 'passive of G: to be cooked',
                   'C': 'to have (someone) cook, to let cook',
                   'Cp': 'passive of C: to be had cooked',
                   'tD': 'to be cooked through, to ripen'},
           'ܒܥܠ': {'G': 'to marry, to take as husband',
                   'Gp': 'passive of G: to be married',
                   'C': 'to give in marriage, to cause to marry',
                   'Cp': 'passive of C: to be given in marriage',
                   'tD': 'to marry one another, to be wed'},
           'ܘܠܕ': {'G': 'to give birth, to bear',
                   'Gp': 'passive of G: to be born',
                   'C': 'to beget, to deliver (a child)',
                   'Cp': 'passive of C: to be begotten, to be delivered'},
           'ܝܢܩ': {'G': 'to suck, to suckle',
                   'Gp': 'passive of G: to be suckled',
                   'C': 'to nurse, to give suck to',
                   'Cp': 'passive of C: to be nursed'},
           'ܚܪܫ': {'G': 'to plow',
                   'Gp': 'passive of G: to be plowed',
                   'D': 'to plow thoroughly, to break up (a field)',
                   'Dp': 'passive of D: to be broken up',
                   'C': 'to set (someone) to plowing, to have (a field) plowed',
                   'Cp': 'passive of C: to be set to plowing'},
           'ܠܒܣ': {'G': 'to wear, to put on',
                   'Gp': 'passive of G: to be worn',
                   'D': 'to coat, to cover',
                   'Dp': 'passive of D: to be coated, to be covered',
                   'C': 'to clothe, to dress (someone)',
                   'Cp': 'passive of C: to be clothed',
                   'tD': 'to get dressed, to dress oneself'},
           'ܚܨܢ': {'G': 'to embrace, to hug',
                   'Gp': 'passive of G: to be embraced',
                   'D': 'to foster, to cherish, to bring up (a child)',
                   'Dp': 'passive of D: to be fostered',
                   'tD': 'to embrace one another (assumes a plural subject)'},
           'ܒܪܩ': {'G': 'to flash, to lighten, to shine',
                   'C': 'to flash (a signal), to signal, to telegraph',
                   'Cp': 'passive of C: to be signalled'},
           'ܠܘܫ': {'G': 'to knead, to twist',
                   'Gp': 'passive of G: to be kneaded, to be twisted',
                   'D': 'to knead thoroughly, to wind tightly',
                   'Dp': 'passive of D: to be kneaded thoroughly',
                   'tD': 'to become entwined, to blend together'},
           'ܢܚܪ': {'G': 'to snore, to snort, to sneeze'},
           'ܡܘܬ': {'G': 'to die',
                   'C': 'to put to death, to kill',
                   'Cp': 'passive of C: to be put to death'},
           'ܛܡܐ': {'G': 'to thirst, to be thirsty',
                   'D': 'to make thirsty, to parch',
                   'Dp': 'passive of D: to be made thirsty'},
           'ܥܠܝ': {'G': 'to ascend, to go up',
                   'Gp': 'passive of G: to be ascended, to be climbed',
                   'C': 'to raise, to bring up, to offer up',
                   'Cp': 'passive of C: to be raised, to be offered up',
                   'tD': 'to rise above, to be exalted'},
           'ܣܠܩ': {'G': 'to boil (food), to blanch',
                   'Gp': 'passive of G: to be boiled',
                   'D': 'to boil thoroughly, to parboil',
                   'Dp': 'passive of D: to be parboiled',
                   'C': 'to have (something) boiled',
                   'Cp': 'passive of C: to be had boiled',
                   'tD': 'to be boiled through, to come to a boil'},
           'ܚܣܒ': {'G': 'to think, to reckon, to count',
                   'Gp': 'passive of G: to be reckoned, to be considered',
                   'D': 'to calculate, to compute',
                   'Dp': 'passive of D: to be computed',
                   'C': 'to hold important, to value',
                   'Cp': 'passive of C: to be held important',
                   'tD': 'to take into account, to be considerate'},
           'ܚܠܦ': {'G': 'to pass, to pass by, to replace',
                   'Gp': 'passive of G: to be replaced',
                   'D': 'to leave behind, to appoint as successor',
                   'Dp': 'passive of D: to be left behind',
                   'tD': 'to alternate, to change places, to be replaced in turn'},
           'ܘܒܠ': {'G': 'to bear, to carry along',
                   'Gp': 'passive of G: to be borne, to be carried',
                   'C': 'to lead, to conduct, to transport',
                   'Cp': 'passive of C: to be led, to be transported'},
           'ܩܪܒ': {'G': 'to come near, to approach',
                   'C': 'to offer, to present, to bring near',
                   'Cp': 'passive of C: to be offered',
                   'tD': 'to draw near, to approach gradually'},
           'ܚܡܕ': {'G': 'to desire, to covet, to delight in',
                   'Gp': 'passive of G: to be desired',
                   'D': 'to cherish, to prize highly, to extol',
                   'Dp': 'passive of D: to be extolled, to be prized',
                   'C': 'to make desirable',
                   'Cp': 'passive of C: to be made desirable',
                   'tD': 'to be desirable, to make oneself desirable'},
           'ܚܪܐ': {'G': 'to defecate'},
           'ܥܒܪ': {'G': 'to cross, to traverse, to pass over',
                   'Gp': 'passive of G: to be crossed',
                   'D': 'to convey, to express, to interpret',
                   'Dp': 'passive of D: to be conveyed, to be expressed',
                   'C': 'to transfer, to bring across, to pass on',
                   'Cp': 'passive of C: to be transferred',
                   'tD': 'to find expression, to be interpreted'},
           'ܦܬܠ': {'G': 'to twist, to plait, to twine',
                   'Gp': 'passive of G: to be twisted',
                   'D': 'to twist tightly, to twine thoroughly',
                   'Dp': 'passive of D: to be twisted tightly',
                   'tD': 'to writhe, to wriggle, to twist oneself'},
           'ܫܟܪ': {'G': 'to thank, to be grateful to',
                   'Gp': 'passive of G: to be thanked',
                   'D': 'to thank profusely, to extol',
                   'Dp': 'passive of D: to be extolled',
                   'tD': 'to give thanks, to be grateful'},
           'ܣܒܛ': {'G': 'to beat, to flog',
                   'Gp': 'passive of G: to be beaten',
                   'D': 'to thrash, to beat repeatedly',
                   'Dp': 'passive of D: to be thrashed',
                   'C': 'to have (someone) beaten',
                   'Cp': 'passive of C: to be had beaten',
                   'tD': 'to scuffle, to beat one another (assumes a plural subject)'},
           'ܒܪܐ 2': {'G': 'to create (ex nihilo)',
                   'Gp': 'passive of G: to be created',
                   'D': 'to clear, to absolve',
                   'Dp': 'passive of D: to be cleared, to be absolved',
                   'C': 'to heal, to cure',
                   'Cp': 'passive of C: to be healed'},
           'ܗܠܟ': {'G': 'to go away, to depart, to perish',
                   'D': 'to walk about, to go back and forth',
                   'C': 'to lead away, to take away, to destroy',
                   'Cp': 'passive of C: to be led away, to be destroyed',
                   'tD': 'to walk about, to conduct oneself'},
           'ܘܪܕ': {'G': 'to descend, to go down',
                   'C': 'to bring down, to lower',
                   'Cp': 'passive of C: to be brought down'},
           'ܩܪܨ': {'G': 'to pinch, to poke',
                   'Gp': 'passive of G: to be pinched',
                   'D': 'to pinch repeatedly, to nip',
                   'Dp': 'passive of D: to be nipped',
                   'tD': 'to nip at each other (assumes a plural subject)'},
           'ܪܡܝ': {'G': 'to throw, to cast, to hurl',
                   'Gp': 'passive of G: to be thrown',
                   'D': 'to pelt, to hurl repeatedly',
                   'Dp': 'passive of D: to be pelted',
                   'tD': 'to throw oneself, to hurl oneself, to rush'},
           'ܚܨܕ': {'G': 'to reap, to harvest, to mow',
                   'Gp': 'passive of G: to be reaped',
                   'D': 'to reap thoroughly, to harvest in quantity',
                   'Dp': 'passive of D: to be harvested in quantity'},
           'ܢܥܡ': {'G': 'to please',
                   'Gp': 'passive of G: to be pleased, to be delighted',
                   'D': 'to pamper, to indulge',
                   'Dp': 'passive of D: to be pampered',
                   'tD': 'to enjoy comfort, to live in ease'},
           'ܫܒܪ': {'G': 'to break, to rupture',
                   'Gp': 'passive of G: to be broken',
                   'D': 'to shatter, to smash to pieces',
                   'Dp': 'passive of D: to be shattered',
                   'tD': 'to shatter, to break apart'},
           'ܨܝܕ': {'G': 'to hunt',
                   'Gp': 'passive of G: to be hunted',
                   'D': 'to snare, to hunt at random, to dupe',
                   'Dp': 'passive of D: to be snared, to be duped',
                   'tD': 'to be caught, to hunt for oneself'},
           'ܚܕܫ': {'G': 'to become new',
                   'D': 'to renew, to innovate, to restore',
                   'Dp': 'passive of D: to be renewed',
                   'tD': 'to renew oneself, to be renewed'},
           'ܛܚܢ': {'G': 'to grind, to mill',
                   'Gp': 'passive of G: to be ground',
                   'D': 'to grind finely, to pulverize',
                   'Dp': 'passive of D: to be ground fine',
                   'tD': 'to be ground down, to wear away'},
           'ܚܦܫ': {'G': 'to gather, to search out',
                   'Gp': 'passive of G: to be gathered, to be searched out',
                   'D': 'to look for, to search for, to seek',
                   'Dp': 'passive of D: to be sought',
                   'tD': 'to disguise oneself'},
           'ܥܨܪ': {'G': 'to squeeze',
                   'Gp': 'passive of G: to be squeezed',
                   'D': 'to squeeze hard, to wring out',
                   'tD': 'to squeeze oneself, to be crowded'},
           'ܩܛܠ': {'G': 'to kill',
                   'Gp': 'passive of G: to be killed',
                   'D': 'to massacre, to slaughter',
                   'Dp': 'passive of D: to be massacred',
                   'tD': 'to kill one another, to fight to the death'},
           'ܨܚܟ': {'G': 'to laugh',
                   'D': 'to jest, to mock',
                   'Dp': 'passive of D: to be mocked',
                   'C': 'to make laugh, to amuse',
                   'Cp': 'passive of C: to be amused'},
           'ܡܠܐ': {'G': 'to fill',
                   'Gp': 'passive of G: to be filled',
                   'tD': 'to fill up, to become full'},
           'ܢܦܠ': {'G': 'to fall, to fall down',
                   'Gp': 'passive of G: to be fallen upon',
                   'D': 'to overthrow, to fell, to cast down',
                   'Dp': 'passive of D: to be overthrown',
                   'C': 'to drop, to let fall, to cause to fall',
                   'Cp': 'passive of C: to be dropped',
                   'tD': 'to fall upon, to attack, to prostrate oneself'},
           'ܘܩܥ': {'G': 'to happen, to befall'},
           'ܩܪܝܪ': {'G': 'to be cold', 'D': 'to cool, to chill', 'Dp': 'passive of D: to be cooled, to be chilled',
                    'tD': 'to cool down, to catch a chill'},
           'ܪܒܒ': {'G': 'to become many, to multiply, to increase',
                   'C': 'to make many, to multiply (transitive)',
                   'Cp': 'passive of C: to be made many'},
           'ܟܒܣ': {'G': 'to subdue, to subjugate, to tread down', 'Gp': 'passive of G: to be subdued',
                   'D': 'to conquer, to occupy, to press hard', 'Dp': 'passive of D: to be conquered'},
           'ܪܡܫ': {'G': 'to creep, to teem, to move about in swarms'},
           'ܕܒܒ': {'G': 'to creep, to crawl, to advance stealthily, to steal in',
                   'D': 'to creep about, to spread, to pervade',
                   'C': 'to bring in stealthily, to infiltrate',
                   'Cp': 'passive of C: to be brought in stealthily'},
           'ܦܥܠ': {'G': 'to do, to make, to act', 'Gp': 'passive of G: to be done, to be made',
                   'D': 'to carry out, to put into action, to activate',
                   'Dp': 'passive of D: to be carried out'},
           'ܥܒܕ': {'G': 'to serve, to work, to worship', 'Gp': 'passive of G: to be served, to be worshipped',
                   'C': 'to make serve, to enslave', 'Cp': 'passive of C: to be enslaved',
                   'tD': 'to worship devoutly, to devote oneself to service'},
           'ܣܓܕ': {'G': 'to bow down, to prostrate oneself, to worship'},
           'ܦܩܕ': {'G': 'to visit, to attend to, to call to account, to punish',
                   'Gp': 'passive of G: to be visited, to be missed',
                   'C': 'to appoint, to put in charge', 'D': 'to command, to charge'},
           'ܐܡܪ': {'G': 'to say', 'Gp': 'passive of G: to be said', 'C': 'to make say, to have (someone) say',
                   'Cp': 'passive of C: to be made to say'},
           'ܩܘܠ': {'G': 'to sound forth, to vocalize, to make sound', 'C': 'to give voice to, to make sound',
                   'Cp': 'passive of C: to be given voice'},
           'ܫܡܪ': {'G': 'to be fruitful, to bear fruit',
                   'C': 'to make fruitful, to cause to bear fruit',
                   'Cp': 'passive of C: to be made fruitful'},
           'ܩܪܐ': {'G': 'to read, to call, to recite',
                   'Gp': 'passive of G: to be read, to be called',
                   'C': 'to read aloud, to have (someone) read',
                   'Cp': 'passive of C: to be read aloud'},
           'ܫܗܕ': {'G': 'to testify, to witness',
                   'Gp': 'passive of G: to be witnessed',
                   'D': 'to attest, to certify',
                   'Dp': 'passive of D: to be certified',
                   'C': 'to call as witness, to have (someone) testify',
                   'Cp': 'passive of C: to be called as witness',
                   'tD': 'to give the testimony, to profess, to bear witness formally'},
           'ܚܦܪ': {'G': 'to dig',
                   'Gp': 'passive of G: to be dug',
                   'D': 'to dig thoroughly, to excavate',
                   'Dp': 'passive of D: to be excavated',
                   'tD': 'to dig oneself in, to burrow'},
           'ܣܚܢ': {'G': 'to heat, to warm up',
                   'Gp': 'passive of G: to be heated',
                   'D': 'to heat thoroughly, to bring up to heat',
                   'Dp': 'passive of D: to be heated thoroughly',
                   'tD': 'to warm oneself, to heat up gradually'},
           'ܙܡܪ': {'G': 'to sing, to make music',
                   'Gp': 'passive of G: to be sung, to be played',
                   'D': 'to play (a pipe), to sing praise',
                   'Dp': 'passive of D: to be played, to be sung in praise',
                   'C': 'to lead in song, to have (someone) sing',
                   'Cp': 'passive of C: to be led in song'},
           'ܟܘܢ': {'G': 'to be equal; to be firm; to be established',
                   'D': 'to form, to constitute, to establish',
                   'Dp': 'passive of D: to be formed, to be constituted',
                   'C': 'to prepare, to set up',
                   'Cp': 'passive of C: to be prepared',
                   'tD': 'to be formed, to take shape, to consist of'},
           'ܐܒܝ': {'G': 'to will, to want, to be willing',
                   'Gp': 'passive of G: to be wanted',
                   'D': 'to insist on, to will strongly',
                   'Dp': 'passive of D: to be insisted on',
                   'C': 'to make willing, to persuade, to induce',
                   'Cp': 'passive of C: to be persuaded',
                   'tD': 'to hold oneself back, to refuse, to be reluctant'},
           'ܟܦܪ': {'G': 'to cover, to conceal',
                   'Gp': 'passive of G: to be covered',
                   'D': 'to atone, to expiate, to forgive',
                   'Dp': 'passive of D: to be atoned for, to be forgiven',
                   'tD': 'to make atonement, to be atoned for'},
           'ܒܪܟ': {'G': 'to kneel',
                   'D': 'to bless',
                   'Dp': 'passive of D: to be blessed',
                   'C': 'to make kneel, to bring to the knees',
                   'Cp': 'passive of C: to be brought to the knees',
                   'tD': 'to bless oneself, to receive a blessing'},
           'ܪܚܡ': {'G': 'to have mercy on, to pity',
                   'Gp': 'passive of G: to be shown mercy',
                   'D': 'to plead for mercy for, to invoke mercy on',
                   'Dp': 'passive of D: to be pleaded for',
                   'C': 'to move to pity, to make merciful',
                   'Cp': 'passive of C: to be moved to pity',
                   'tD': 'to show mercy to one another (assumes a plural subject)'},
           'ܪܘܚ': {'G': 'to spread out, to be spacious',
                   'D': 'to refresh, to air out',
                   'Dp': 'passive of D: to be refreshed',
                   'C': 'to make room, to give relief, to profit',
                   'Cp': 'passive of C: to be relieved',
                   'tD': 'to take the air, to be refreshed'},
           'ܙܒܚ': {'G': 'to slaughter, to massacre',
                   'Gp': 'passive of G: to be slaughtered',
                   'D': 'to slaughter in numbers, to massacre',
                   'Dp': 'passive of D: to be massacred',
                   'C': 'to have (someone) slaughter',
                   'Cp': 'passive of C: to be had slaughtered',
                   'tD': 'to be slaughtered in numbers'},
           'ܣܡܥ': {'G': 'to hear, to listen',
                   'Gp': 'passive of G: to be heard',
                   'D': 'to recite, to proclaim',
                   'Dp': 'passive of D: to be recited',
                   'C': 'to make hear, to announce',
                   'Cp': 'passive of C: to be announced',
                   'tD': 'to listen closely, to eavesdrop'},
           'ܢܦܚ': {'G': 'to blow, to exhale, to breathe',
                   'Gp': 'passive of G: to be blown',
                   'D': 'to inflate, to blow up, to puff up',
                   'Dp': 'passive of D: to be inflated',
                   'tD': 'to swell up, to puff up'},
           'ܡܣܚ': {'G': 'to anoint, to rub with oil',
                   'Gp': 'passive of G: to be anointed',
                   'D': 'to wipe off, to rub down, to anoint solemnly',
                   'Dp': 'passive of D: to be wiped off, to be anointed solemnly',
                   'tD': 'to rub oneself, to anoint oneself'},
           'ܘܕܥ': {'G': 'to know',
                   'Gp': 'passive of G: to be known',
                   'C': 'to inform, to announce, to make known',
                   'Cp': 'passive of C: to be informed',
                   'tD': 'to become acquainted, to introduce oneself, to become known'},
           'ܨܒܥ': {'G': 'to paint, to dye',
                   'Gp': 'passive of G: to be painted, to be dyed',
                   'D': 'to tint, to paint in detail, to colour thoroughly',
                   'Dp': 'passive of D: to be tinted',
                   'tD': 'to take on colour, to be dyed, to put on make-up'},
           'ܨܒܥ 2': {'G': 'to point, to indicate',
                   'Gp': 'passive of G: to be pointed out',
                   'D': 'to point out in detail, to designate one by one',
                   'Dp': 'passive of D: to be designated'},
           'ܙܪܥ': {'G': 'to sow, to plant',
                   'Gp': 'passive of G: to be sown',
                   'D': 'to sow widely, to scatter, to disseminate',
                   'Dp': 'passive of D: to be scattered, to be disseminated',
                   'C': 'to make fertile, to have (someone) sow',
                   'Cp': 'passive of C: to be made fertile'},
           'ܦܬܚ': {'G': 'to open, to begin',
                   'Gp': 'passive of G: to be opened',
                   'D': 'to open wide, to develop, to unfold',
                   'Dp': 'passive of D: to be developed',
                   'tD': 'to develop, to blossom, to open out'},
           'ܕܪܘ': {'G': 'to winnow, to scatter',
                   'Gp': 'passive of G: to be winnowed, to be scattered',
                   'D': 'to scatter widely, to disperse',
                   'Dp': 'passive of D: to be dispersed',
                   'tD': 'to scatter, to disperse, to be carried away'},
           'ܢܕܘ': {'G': 'to summon, to call, to cast out',
                   'Gp': 'passive of G: to be summoned, to be cast out',
                   'D': 'to proclaim, to announce, to call out',
                   'Dp': 'passive of D: to be proclaimed',
                   'tD': 'to call to one another, to assemble (assumes a plural subject)'},
           'ܣܐܠ': {'G': 'to ask, to inquire, to borrow',
                   'Gp': 'passive of G: to be asked',
                   'D': 'to question closely, to interrogate',
                   'Dp': 'passive of D: to be questioned',
                   'C': 'to lend, to let (someone) borrow',
                   'Cp': 'passive of C: to be lent',
                   'tD': 'to ask one another, to wonder (assumes a plural subject)'},
           'ܪܐܝ': {'G': 'to see, to perceive',
                   'Gp': 'passive of G: to be seen',
                   'D': 'to display, to make a show to',
                   'Dp': 'passive of D: to be displayed',
                   'C': 'to show, to let see',
                   'Cp': 'passive of C: to be shown',
                   'tD': 'to see each other, to appear, to be seen'},
           # PROVISIONAL: the user gave no meanings for ܪܥܝ; these follow the Hebrew/Arabic stems and await a ruling
           'ܪܥܝ': {'G': 'to herd, to shepherd, to pasture', 'Gp': 'passive of G: to be herded',
                   'D': 'to tend closely, to shepherd with care', 'Dp': 'passive of D: to be tended closely',
                   'C': 'to put out to pasture, to let graze', 'Cp': 'passive of C: to be put out to pasture',
                   'tD': 'to come under someone\'s care, to be looked after'},
           # PROVISIONAL: stems proposed from the sources (Jastrow's "knead" for D), awaiting the user's OK
           'ܓܒܠ': {'G': 'to form, to fashion, to shape', 'Gp': 'passive of G: to be formed, to be fashioned',
                   'D': 'to knead, to mold, to work into shape', 'Dp': 'passive of D: to be kneaded, to be molded',
                   'tD': 'to take shape, to be formed'},
           'ܠܩܚ': {'G': 'to take, to seize', 'Gp': 'passive of G: to be taken'},
           # PROVISIONAL: stems proposed from the sources, awaiting the user's OK
           'ܢܛܪ': {'G': 'to keep, to guard, to observe', 'Gp': 'passive of G: to be kept, to be guarded'},
           # PROVISIONAL: stems proposed from the sources (Syriac mazakke "acquit" for D), awaiting the user's OK
           'ܙܟܐ 2': {'G': 'to be pure, to be clean, to be innocent',
                   'D': 'to purify, to cleanse, to acquit, to declare innocent',
                   'Dp': 'passive of D: to be purified, to be acquitted'},
           # PROVISIONAL: stems proposed from the sources (Hebrew hiphil "give rest" for D), awaiting the user's OK
           'ܢܘܚ': {'G': 'to rest, to cease from labor',
                   'D': 'to give rest to, to refresh',
                   'Dp': 'passive of D: to be given rest'},
           # PROVISIONAL: D proposed from Arabic Form II and Syriac pael, awaiting the user's OK
           'ܘܩܪ': {'G': 'to be precious, to be held in honor',
                   'D': 'to honor, to revere',
                   'Dp': 'passive of D: to be honored'},
           # PROVISIONAL: C proposed per the user's ruling ("the causative on ܛܘܠܐ's root"), awaiting the OK of the rest
           'ܛܘܠ 2': {'G': 'to be long',
                   'C': 'to lengthen',
                   'Cp': 'passive of C: to be lengthened'},
           # PROVISIONAL: G only proposed (Arabic Form I intransitive), derived stems open
           'ܙܢܝ': {'G': 'to commit fornication, to commit adultery'},
           # PROVISIONAL: G/Gp proposed, derived stems open
           'ܣܪܩ': {'G': 'to steal', 'Gp': 'passive of G: to be stolen'},
           # PROVISIONAL: G/D/Dp proposed from Arabic Forms I-II and the Hebrew root, awaiting the user's OK
           'ܟܙܒ': {'G': 'to lie, to tell a lie',
                   'D': 'to call a liar, to reject as false',
                   'Dp': 'passive of D: to be called a liar'}}
ABSENT = {
    'ܚܠܥ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
    'ܫܢܐ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
    'ܚܛܐ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
    'ܦܣܥ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
    'ܐܫܝܡ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
    'ܩܢܝܐ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
          'ܪܘܛ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'},
          'ܒܟܝ 2': {'Gp', 'D', 'Dp', 'Cp', 'tD'},
          'ܘܩܕ': {'Gp', 'D', 'Dp', 'Cp', 'tD'},
          'ܘܗܒ': {'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܡܪܝܪ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܒܥܝܕ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܢܫܟ': {'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܣܬܝ': {'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܐܬܝ': {'Gp', 'D', 'Dp', 'tD'}, 'ܒܗܝܡ': {'Gp'}, 'ܨܥܝܪ': {'Gp'}, 'ܣܡܝܢ': {'Gp'}, 'ܣܠܝܡ': {'Gp'}, 'ܡܬܝܩ': {'Gp'}, 'ܚܪܝܡ': {'Gp'}, 'ܚܡܝܨ': {'Gp', 'C', 'Cp'}, 'ܚܣܝܢ': {'Gp'}, 'ܒܪܝܪ': {'Gp'}, 'ܩܕܝܣ': {'Gp'}, 'ܡܠܟ': {'D', 'Dp', 'tD'}, 'ܐܚܙ': {'C', 'Cp'}, 'ܒܛܠ': {'Gp'}, 'ܒܢܝ': {'D', 'Dp'}, 'ܒܣܠ': ['D', 'Dp'], 'ܒܥܠ': ['D', 'Dp'], 'ܘܠܕ': ['D', 'Dp', 'tD'], 'ܝܢܩ': ['D', 'Dp', 'tD'], 'ܚܪܫ': ['tD'], 'ܚܨܢ': ['C', 'Cp'], 'ܒܪܩ': ['Gp', 'D', 'Dp', 'tD'], 'ܠܘܫ': ['C', 'Cp'], 'ܢܚܪ': ['Gp', 'D', 'Dp', 'C', 'Cp', 'tD'], 'ܡܘܬ': ['Gp', 'D', 'Dp', 'tD'], 'ܛܡܐ': ['Gp', 'C', 'Cp', 'tD'], 'ܥܠܝ': ['D', 'Dp'], 'ܚܠܦ': ['C', 'Cp'], 'ܘܒܠ': ['D', 'Dp', 'tD'], 'ܩܪܒ': ['Gp', 'D', 'Dp'], 'ܚܪܐ': ['Gp', 'D', 'Dp', 'C', 'Cp', 'tD'], 'ܦܬܠ': ['C', 'Cp'], 'ܫܟܪ': ['C', 'Cp'], 'ܒܪܐ 2': ['tD'], 'ܗܠܟ': ['Gp', 'Dp'], 'ܘܪܕ': ['Gp', 'D', 'Dp', 'tD'], 'ܩܪܨ': ['C', 'Cp'], 'ܪܡܝ': ['C', 'Cp'], 'ܚܨܕ': ['C', 'Cp', 'tD'], 'ܢܥܡ': ['C', 'Cp'], 'ܫܒܪ': ['C', 'Cp'], 'ܨܝܕ': ['C', 'Cp'], 'ܚܕܫ': ['Gp', 'C', 'Cp'], 'ܛܚܢ': ['C', 'Cp'], 'ܚܦܫ': ['C', 'Cp'], 'ܩܪܐ': ['D', 'Dp', 'tD'], 'ܚܦܪ': ['C', 'Cp'], 'ܣܚܢ': ['C', 'Cp'], 'ܙܡܪ': ['tD'], 'ܟܘܢ': ['Gp'], 'ܟܦܪ': ['C', 'Cp'], 'ܒܪܟ': ['Gp'], 'ܪܘܚ': ['Gp'], 'ܢܦܚ': ['C', 'Cp'], 'ܡܣܚ': ['C', 'Cp'], 'ܘܕܥ': ['D', 'Dp'], 'ܨܒܥ': ['C', 'Cp'], 'ܨܒܥ 2': ['C', 'Cp', 'tD'], 'ܙܪܥ': ['tD'], 'ܦܬܚ': ['C', 'Cp'], 'ܕܪܘ': ['C', 'Cp'], 'ܢܕܘ': ['C', 'Cp'], 'ܡܠܐ': ['D', 'Dp', 'C', 'Cp'], 'ܨܚܟ': ['Gp', 'tD'], 'ܩܛܠ': ['C', 'Cp'], 'ܥܨܪ': ['Dp', 'C', 'Cp'], 'ܘܩܥ': ['Gp', 'D', 'Dp', 'C', 'Cp', 'tD'], 'ܩܪܝܪ': ['Gp', 'C', 'Cp'], 'ܐܡܪ': ['D', 'Dp', 'tD'], 'ܩܘܠ': ['Gp', 'D', 'Dp', 'tD'], 'ܫܡܪ': ['Gp', 'D', 'Dp', 'tD'], 'ܪܒܒ': ['Gp', 'D', 'Dp', 'tD'], 'ܟܒܣ': ['C', 'Cp', 'tD'], 'ܪܡܫ': ['Gp', 'D', 'Dp', 'C', 'Cp', 'tD'], 'ܕܒܒ': ['Gp', 'Dp', 'tD'], 'ܦܥܠ': ['C', 'Cp', 'tD'], 'ܥܒܕ': ['D', 'Dp'], 'ܣܓܕ': ['Gp', 'D', 'Dp', 'C', 'Cp', 'tD'], 'ܦܩܕ': ['Cp', 'Dp', 'tD'], 'ܓܒܠ': {'C', 'Cp'}, 'ܠܩܚ': {'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܢܛܪ': {'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܙܟܐ 2': {'Gp', 'C', 'Cp', 'tD'}, 'ܢܘܚ': {'Gp', 'C', 'Cp', 'tD'}, 'ܘܩܪ': {'Gp', 'C', 'Cp', 'tD'}, 'ܛܘܠ 2': {'Gp', 'D', 'Dp', 'tD'}, 'ܙܢܝ': {'Gp', 'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܣܪܩ': {'D', 'Dp', 'C', 'Cp', 'tD'}, 'ܟܙܒ': {'Gp', 'C', 'Cp', 'tD'}}  # word -> stems it does NOT have (property false, no tables)
VOCALIZED = {'ܟܬܒ', 'ܡܠܟ', 'ܣܡܥ'}  # extra words shown vocalized; otherwise every root without ܐ ܘ ܝ is vocalized and weak roots show romanization + plain spelling only


def main(L, words):
    for w in words:
        p = os.path.join(L, w + '.md'); t = open(p).read()
        m = re.search(r'^\|\s*Root\s*\|\s*(.*?)\s*\|\s*$', t, re.M)
        root = re.sub(r'\[\[.*?\\\|(.*?)\]\]', r'\1', m.group(1)).replace('-', '')
        c1, c2, c3 = root
        assert not (c3 in 'ܝܐܘ' and c2 in 'ܘܝ'), (w, 'only strong, I-aleph, hollow and III-yod roots are supported')
        pass
        global VOCAL, HOLLOW, IIIY, IIIC, HOLLOW_V
        VOCAL = w in VOCALIZED or not (c1 in 'ܐܘܝ' or c2 in 'ܘܝ' or c3 in 'ܐܘܝ')  # strong roots show the vocalized Syriac (as the old strong pages did)
        HOLLOW = c2 in 'ܘܝ'
        lat = re.search(r'^\|\s*Latin\s*\|\s*(.*?)\s*\|\s*$', t, re.M).group(1)
        mv = re.search('[ôêûî]', lat)
        HOLLOW_V = mv.group(0) if HOLLOW and mv else None
        IIIY = c3 in 'ܝܐܘ'; IIIC = c3 if IIIY else ''
        c2t, c3t = c2, c3
        if not (c1 in 'ܐܘܝ' or c2 in 'ܘܝ' or c3 in 'ܐܘܝ'):  # strong root: take v / f for ܒ / ܦ from the Latin row (zavaḥ, ḥafar)
            import unicodedata
            ml = re.match(r'^(.+?)a(.+?)a(.+)$', unicodedata.normalize('NFC', lat.replace('ˈ', '').replace('.', '')))
            if ml:
                if c2 == 'ܒ' and ml.group(2) == 'v' or c2 == 'ܦ' and ml.group(2) == 'f': c2t = ('L', c2, ml.group(2))
                if c3 == 'ܒ' and ml.group(3) == 'v' or c3 == 'ܦ' and ml.group(3) == 'f': c3t = ('L', c3, ml.group(3))
        stative = 'stative' in re.search(r'^\|\s*Part of speech\s*\|\s*(.*?)\s*\|\s*$', t, re.M).group(1)
        S = stems(('R', 'ܐ') if c1 == 'ܐ' else c1, c2, c3, c2t, c3t, stative)
        head = t[:t.index('## Stems')] if '## Stems' in t else t[:t.index('## Forms')]
        # YAML: all seven stems true
        fm_end = head.index('\n---\n', 4)
        fm, body = head[:fm_end], head[fm_end:]
        fm = re.sub(r'^stem-[a-z]+: .*\n?', '', fm, flags=re.M)
        absent = ABSENT.get(w, set())
        add = ''.join(f"stem-{s.lower()}: {'false' if s in absent else 'true'}\n" for s in S)
        mm = re.search(r'^(proto-semitic|swadesh|date-last-perfect):', fm, re.M)
        fm = fm[:mm.start()] + add + fm[mm.start():] if mm else fm.rstrip('\n') + '\n' + add.rstrip('\n')
        head = fm + body
        mean = MEANING[w]
        out = ["## Stems\n",
               "Which stems this verb has, as true/false properties (`stem-g`, `stem-gp`, `stem-d`, `stem-dp`, `stem-c`, `stem-cp`, `stem-td`). "
               "No stem is assumed; \"not checked\" means no one has decided yet. " + ("This verb has all seven stems." if not absent else "This verb lacks " + ", ".join(sorted(absent, key=list(S).index)) + " (false); its other stems follow.") + "\n",
               "| Stem | Exists | Past 3m | Non-past 3m | Meaning |", "| --- | --- | --- | --- | --- |"]
        for s, d in S.items():
            if s in absent:
                out.append(f"| {s} | ✗ | | | no {s} stem |"); continue
            pst = render(fuse(ap(d['past'], [])))[1:]; non = render(fuse(ap(['ܝ', d['pre']] + d['non'], [])))[1:]
            out.append(f"| {s} | ✓ | *{pst[0]}* {pst[1]} | *{non[0]}* {non[1]} | {mean[s]} |")
        out.append("\n### Definitions\n")
        for s, d in S.items():
            if s in absent: continue
            pst = render(fuse(ap(d['past'], [])))[1:]
            out.append(f"- **{s}** *{pst[0]}* {pst[1]}: {mean[s]}.")
        if absent:
            out.append(f"- This verb has no {', '.join(sorted(absent, key=list(S).index))} stem{'s' if len(absent) > 1 else ''}.")
        out.append("\n### Recognizing the stems\n")
        plain = {s2: render(fuse(ap(d2['past'], [])))[2] for s2, d2 in S.items() if s2 not in absent}
        by = {}
        for s2, pl in plain.items(): by.setdefault(pl, []).append(s2)
        out.append("In the unvocalized spelling (the gemination mark is optional and left out), the past 3m of each stem is: " +
                   "; ".join(f"{s2} {pl}" for s2, pl in plain.items()) + ". " +
                   " ".join(f"{' and '.join(v)} are spelled alike unless the shadda is written, as in Hebrew and Arabic." for v in by.values() if len(v) > 1) + "\n")
        out.append("## Forms\n")
        klass = "an I-yod verb" if c1 == 'ܝ' and not IIIY else "an I-waw verb" if c1 == 'ܘ' and not IIIY else ({'ܝ': "a III-yod verb", 'ܘ': "a III-waw verb", 'ܐ': "a III-aleph verb"}[c3]) + (" with a guttural middle radical" if c2 in 'ܥܚܗ' else "") if IIIY else "a hollow verb" if HOLLOW else "an I-aleph verb" if c1 == 'ܐ' else "a stative verb" if stative else "a stative verb" if stative else "a strong triliteral verb"
        cells = "the vocalized Syriac, the romanization and the plain spelling" if VOCAL else "the romanization and the plain spelling"
        stative_aleph = stative and IIIC == 'ܐ'
        if stative_aleph:
            klass = "a III-aleph stative verb"
        out.append(f"The conjugation of {klass} in each of its stems, from the templates in [[Morphophonology]]. "
                   f"The citation form is the 3m past. Each cell gives {cells}." +
                   (f" The final {({'ܝ': 'y', 'ܘ': 'w', 'ܐ': 'ʾ'})[c3]} contracts with the preceding a to {({'ܝ': 'ê', 'ܘ': 'ô', 'ܐ': 'â'})[c3]} (see [[Morphophonology]])." if IIIY and not stative_aleph else "") +
                   (" The root aleph remains a glottal stop after stative *î*." if stative_aleph else "") + (" In the G stem the vowel *î* is the second vowel of the stem and stays in every finite form; a stative has no passive, so it has no Gp." if stative else "") +
                   (" The derived stems are those of a strong verb." if stative and not IIIY else "") + (" The middle guttural cannot be geminated, so the D, Dp and tD stems lengthen the vowel after it instead, written with an aleph." if c2 in 'ܥܚܗ' else "") + (" In the G stem the central vowel is part of the root and the stem stays CVC; in the derived stems the middle radical is a full consonant and takes its place in the template." if HOLLOW else "") + "\n")
        for s, d in S.items():
            if s in absent: continue
            out.append(f"### {LABEL[s]}: {mean[s].split(':')[0]}\n")
            out.append(tables(s, d))
        open(p, 'w').write(head.rstrip('\n') + '\n\n' + '\n'.join(out).rstrip('\n') + '\n')
        ms_frontmatter.sync(p)
        print('built', w)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
