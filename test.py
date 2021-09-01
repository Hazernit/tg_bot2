def func(a, b=3, c=5, callback=None, **kwargs):
    callback(a, **kwargs)

def pr(a, **kwargs):
    print(a)
    print(kwargs)

func(1, callback=pr, c=3, asd=1)