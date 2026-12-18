"""Finite rational bounds for manuscript 27.

No float participates in a comparison. The analytic identities, order
arguments and theorems about specialization are mathematical inputs.
"""
from fractions import Fraction as Q
from math import comb,isqrt
out={}


def save(k,v):
    out[k]={"rational":str(v),"decimal_display":f"{float(v):.12g}"}


def atan(x,r):
    return sum((-1)**i*x**(2*i+1)/(2*i+1) for i in range(r))


def root(x):
    x=Q(x)
    n=10**12
    z=isqrt(x.numerator*n*n//x.denominator)
    a,b=Q(z,n),Q(z+1,n)
    assert a*a<=x<b*b
    return a,b


def asinh_sum(x,r):
    return sum((-1)**i*comb(2*i,i)*x**(2*i+1)/(4**i*(2*i+1)) for i in range(r))


def exp_upper(x,r=24):
    assert 0<=x<=1
    t=Q(1);s=t
    for n in range(1,r+1):
        t=t*x/n;s+=t
    return s+t*x/(r+1)/(1-x/(r+2))


def constants():
    pi_low=Q(31415926535,10**10)
    pi_high=pi_low+Q(1,10**10)
    assert pi_low<16*atan(Q(1,5),12)-4*atan(Q(1,239),5)
    assert pi_high>16*atan(Q(1,5),13)-4*atan(Q(1,239),4)
    a,b=root(3)
    n=6000;den=10**16
    # signs of (-1)^(k-1) sin(2 pi k/3), in units sqrt(3)/2.
    vals=(0,1,1,0,-1,-1)
    s=Q(sum(vals[k%6]*den//(k*k) for k in range(1,n+1)),den)
    lo=(s-2*Q(1,(n+1)**2))*a/(2*pi_high)
    hi=(s+Q(n,den)+2*Q(1,(n+1)**2))*b/(2*pi_low)
    assert Q('0.323065')<lo<=hi<Q('0.323067')
    save('log_rho_lower',lo);save('log_rho_upper',hi)
    v=sum(Q((-1)**i,2**(2*i+1)*(2*i+1)**2) for i in range(10))*2/pi_high
    assert Q('.31017')<v
    save('mean_x_lower',v)
    f=lambda x:x**3-6*x**2+5*x-1
    roots=[Q('.30797'),Q('.64310'),Q('5.04891')]
    for a in roots:assert f(a)*f(a+Q(1,10**5))<0
    d=[Q('.38197'),Q('2.61804')]
    for b in d:assert (b*b-3*b+1)*((b-Q(1,10**5))**2-3*(b-Q(1,10**5))+1)<0
    lo=sum(asinh_sum(root(a)[0]/4,8) for a in roots)
    lo-=sum(asinh_sum(root(a)[1]/4,7) for a in d)
    assert lo>Q('.3250')
    save('three_coeff_lower',lo)
    h=Q('.323067')
    assert exp_upper(Q('.28'))<Q('1.3247')
    assert Q('1.3247')**3-Q('1.3247')-1<0
    assert exp_upper(2*h)**2-exp_upper(2*h)<1+Q('0.56')+Q('0.56')**2/2+Q('0.56')**3/6+Q('0.56')**4/24
    # m(A)+m(B) < .28 follows from e^(4H)-e^(2H)<e^.56
    assert 2*exp_upper(2*h)*2*(h-Q('.28'))<1
    assert exp_upper(h)<Q(3,2)


def slack():
    d=Q(13,1000)
    assert Q('.323067')-Q('.31017')<d
    assert exp_upper(3*d)<Q('1.04')
    a=8*root(d)[1]*exp_upper(3*d/2)*Q(17,16)
    a*=root(2*root(Q(5,4))[1]/Q('3.14'))[1]+root(d)[1]
    assert a<Q('.96') and a*exp_upper(d)<1
    save('intermediate_geometric_mean_upper',a)
    # This estimate even allows the term a*(1-a^2) in the numerator.
    assert Q(5,4)**3<Q(2)
    assert (1+Q(8,5)/4)**2>(1+Q(1,4))**3
    assert (3+root(2)[1])*Q(5,4)/8<Q(7,10)
    assert Q(5,4)**3-1<1
    # Interval upper bound p in [0,1/2] via increasing and decreasing factors.
    bound=Q(0)
    for j in range(1000):
        l=Q(j,2000);r=Q(j+1,2000)
        b=(r*(1+Q(8,5)*r*r)+Q(1,54))*(Q(36,25)-Q(16,5)*l*l)
        bound=max(bound,b)
    assert bound<Q('.49')
    save('weighted_majorant_upper',bound)
    k=128*d*Q('1.04')*Q('.49')
    assert k<Q('.85')
    save('squared_norm_upper',k)
    assert Q('.25')+(1-Q('.1')-Q('.1'))**2>Q('.85')
    v=Q('.25')+(root(Q('1.06'))[0]-Q('.24'))**2
    assert v>Q('.87')
    save('third_coefficient_lower',v)
    s=0
    for j in range(1,13):
        t=Q(j,24);p=t/2;z=(1-2*t*t)**2
        s+=z/(128*(p*(1+Q(8,5)*p*p)+Q(1,54))+3*z)
    v=s*Q(7,11)/24
    assert v>Q('.0138')>d
    save('cosine_branch_slack_lower',v)


if __name__=='__main__':
    constants();slack()
    for key,val in out.items():print(key,val['decimal_display'])
