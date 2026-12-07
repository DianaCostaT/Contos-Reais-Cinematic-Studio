def sample(path,t):
    if t<=path[0][0]: return tuple(path[0][1:])
    for a,b in zip(path,path[1:]):
        if t<=b[0]:
            f=(t-a[0])/(b[0]-a[0])
            return tuple(x+(y-x)*f for x,y in zip(a[1:],b[1:]))
    return tuple(path[-1][1:])
