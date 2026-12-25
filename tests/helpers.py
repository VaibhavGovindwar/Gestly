from gestly.core.types import HandObservation, Landmark
def hand(cx=0.5, cy=0.5, pose="neutral", confidence=0.95, t=0.0):
    """Synthetic 21 landmarks. open: fingertips far from wrist; fist: curled."""
    lm=[Landmark(cx,cy)]*21
    lm=list(lm)
    # finger bases
    bases={5:-0.06,9:-0.02,13:0.02,17:0.06}
    for base,dx in bases.items():
        lm[base]=Landmark(cx+dx,cy-0.08)
        if pose=="open":
            lm[base+1]=Landmark(cx+dx,cy-0.16); lm[base+2]=Landmark(cx+dx,cy-0.22)
            lm[base+3]=Landmark(cx+dx,cy-0.28)
        elif pose=="fist":
            lm[base+1]=Landmark(cx+dx,cy-0.12); lm[base+2]=Landmark(cx+dx,cy-0.09)
            lm[base+3]=Landmark(cx+dx,cy-0.06)
        else:  # neutral=two fingers up; one=index only
            up = base in ((5,) if pose=="one" else (5,9))
            lm[base+1]=Landmark(cx+dx,cy-0.16 if up else cy-0.12)
            lm[base+2]=Landmark(cx+dx,cy-0.22 if up else cy-0.09)
            lm[base+3]=Landmark(cx+dx,cy-0.28 if up else cy-0.06)
    for i in (1,2,3,4): lm[i]=Landmark(cx-0.08,cy-0.04*i)
    return HandObservation(tuple(lm),"Right",confidence,t)
def swipe(engine, start_x, end_x, t0=0.0, steps=6, dt=0.08):
    result=None
    for i in range(steps+1):
        x=start_x+(end_x-start_x)*i/steps
        g=engine.update(hand(cx=x), t0+i*dt)
        if g.value!="none": result=g
    return result
