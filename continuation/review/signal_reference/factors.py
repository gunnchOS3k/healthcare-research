"""Small dense operations and right polar decomposition, without reference answers."""
from math import acos, atan2, cos, fsum, hypot, pi, sqrt

I = ((1.,0.,0.),(0.,1.,0.),(0.,0.,1.))
POSITIONS = ((2,1),(0,2),(1,0))


def matrix(r):
    a,b,c,d,e,f = (float(r[k]) for k in ('xy','xz','yx','yz','zx','zy'))
    return ((1.,a,b),(c,1.,d),(e,f,1.))


def transpose(a):
    return tuple(zip(*a))


def apply(a,v):
    return tuple(fsum(x*y for x,y in zip(row,v)) for row in a)


def multiply(a,b):
    return transpose(apply(a,col) for col in transpose(b))


def minus(a,b):
    return tuple(tuple(x-y for x,y in zip(row,col)) for row,col in zip(a,b))


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v,z*u-x*w,x*v-y*u


def det(a):
    return fsum(x*y for x,y in zip(a[0],cross(a[1],a[2])))


def inverse(a):
    d = det(a)
    if abs(d)<1e-14:
        raise ValueError('singular matrix')
    return transpose(tuple(z/d for z in cross(a[i-2],a[i-1])) for i in range(3))


def maxabs(a):
    return max(abs(x) for row in a for x in row)


def polar(c):
    q = c
    for _ in range(20):
        invt = transpose(inverse(q))
        new = tuple(tuple((x+y)*.5 for x,y in zip(r,s)) for r,s in zip(q,invt))
        residual = maxabs(minus(new,q))
        q = new
        if residual<1e-15:
            break
    else:
        raise ArithmeticError('polar solve failed')
    s = multiply(transpose(q),c)
    if max(maxabs(minus(multiply(transpose(q),q),I)),
           maxabs(minus(multiply(q,s),c)),maxabs(minus(s,transpose(s))))>=1e-12:
        raise ArithmeticError('failed factor checks')
    return q,s


def components(c,method):
    if method=='linear':
        q,s = c,c
    elif method in ('polar','log'):
        q,s = polar(c)
    else:
        raise ValueError('unknown decomposition')
    mu = [(s[i][j]+s[j][i])/2 for i,j in POSITIONS]
    eta = [(q[i][j]-q[j][i])/2 for i,j in POSITIONS]
    sine = hypot(*eta)
    if method=='log' and sine:
        angle = atan2(sine,(fsum(q[i][i] for i in range(3))-1)/2)
        eta = [x*angle/sine for x in eta]
    return {'mu_max':1000*max(map(abs,mu)),'eta_max':1000*max(map(abs,eta)),
            'mu_l2':1000*hypot(*mu),'eta_l2':1000*hypot(*eta)}


def singular_limits(x):
    # The eigenvalues of the 3x3 Gram matrix satisfy a depressed cubic
    # after subtracting the mean eigenvalue. Use the outer two roots.
    g = multiply(transpose(x),x)
    center = fsum(g[i][i] for i in range(3))/3
    d = tuple(tuple(v-center*(i==j) for j,v in enumerate(row)) for i,row in enumerate(g))
    scale = sqrt(fsum(t*t for r in d for t in r)/6)
    if scale==0:
        return sqrt(center),sqrt(center)
    angle = acos(max(-1.,min(1.,det(d)/(2*scale**3))))/3
    minimum = center+2*scale*cos(angle+2*pi/3)
    maximum = center+2*scale*cos(angle)
    return sqrt(max(0.,minimum)),sqrt(max(0.,maximum))


def transfer(previous,current):
    rotate,_ = polar(previous)
    for rule,k in [('raw',I),('rotation',rotate),('previous',previous),('current',current)]:
        h = multiply(k,inverse(current))
        lower,upper = singular_limits(h)
        magnitude = max(abs(1-lower),abs(1-upper))
        vector = singular_limits(minus(h,I))[1]
        yield rule,k,lower,upper,magnitude,vector
