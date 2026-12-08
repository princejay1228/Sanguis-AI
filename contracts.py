# MADE BY JAYADEEP J
"""Strict boundary and lossless reference metadata for supported laboratory fields."""
import math,re
from pydantic import BaseModel, ConfigDict, StrictBool, StrictStr, field_validator
from typing import Literal

class HistoryItem(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    role: Literal['user','assistant']
    text: StrictStr
    @field_validator('text')
    @classmethod
    def length(cls,v):
        if not v.strip() or len(v)>1800: raise ValueError('Invalid conversation text')
        return v

class ReviewInput(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    verified: StrictBool
    values: dict
    units: dict[str,StrictStr] = {}
    ranges: dict[str,StrictStr] = {}
    sample: StrictBool=False
    reasoning_consent: StrictBool=False
    allow_baseline: StrictBool=False
    question: StrictStr='Review the verified laboratory values.'
    history: list[HistoryItem]=[]
    @field_validator('question')
    @classmethod
    def question_length(cls,v):
        if not v.strip() or len(v)>1500: raise ValueError('Invalid question')
        return v
    @field_validator('history')
    @classmethod
    def history_length(cls,v):
        if len(v)>8: raise ValueError('At most eight conversation messages')
        return v

def number(v):
    if type(v) not in (str,float,int): raise ValueError('Expected numeric measurement')
    if isinstance(v,str) and not re.fullmatch(r'[+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?',v): raise ValueError('Expected numeric measurement')
    n=float(v)
    if not math.isfinite(n) or n<0: raise ValueError('Invalid measurement')
    return n

def canonical_unit(v):
    return v.strip().replace('μ','µ').replace('u','µ',1) if v.strip().startswith(('umol','μmol')) else v.strip()

def validate_values(raw,units,ranges,expected):
    if not all(isinstance(x,dict) for x in (raw,units,ranges)): raise ValueError('Invalid laboratory data or metadata.')
    unknown=set(raw)|set(units)|set(ranges); unknown-=set(expected)
    if unknown: raise ValueError('Unsupported fields (not discarded): '+', '.join(sorted(map(str,unknown)))+'. Retain these in the original report; this version cannot analyze them.')
    vals={}; outunits={}; outranges={}
    for f,v in raw.items():
        if v is None or v=='': continue
        if f=='Sex':
            if type(v) is not str or v not in ('m','f'): raise ValueError('Invalid recorded sex.')
            n=v
        else:
            try:n=number(v)
            except (ValueError,OverflowError):raise ValueError('Invalid value for '+f+'; verify the original report.')
        u=units.get(f,expected[f]); r=ranges.get(f,'')
        if type(u) is not str or canonical_unit(u)!=expected[f]: raise ValueError('Unit mismatch for '+f+'; expected '+expected[f]+'. Verify and convert explicitly before analysis.')
        if type(r) is not str or len(r)>80 or any(ord(c)<32 for c in r): raise ValueError('Invalid reference interval for '+f+'.')
        vals[f]=n;outunits[f]=u;outranges[f]=r.strip()
    if (set(units)|set(ranges))-set(vals): raise ValueError('Reference metadata without a measurement.')
    return vals,outunits,outranges

def compare_intervals(values,ranges):
    """Compare only explicitly provided, unambiguous numeric intervals in confirmed units."""
    flags={}
    for f,v in values.items():
        if f in ('Age','Sex'):continue
        raw=ranges.get(f,''); m=re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*',raw)
        if not m:flags[f]='Not compared';continue
        lo,hi=map(float,m.groups())
        if not math.isfinite(lo) or not math.isfinite(hi) or lo>hi:flags[f]='Not compared';continue
        flags[f]='Below reported interval' if v<lo else 'Above reported interval' if v>hi else 'Within reported interval'
    return flags
