"""Save in a practice folder beside the three inputs."""
import csv
import math
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def turn(matrix,vector):
    # Return a tuple of three row dot products.
    raise NotImplementedError("rotate a vector")


def describe(series,missing):
    # series maps original sample indices to vectors. missing is a set of indices.
    # Return number kept, adjacent pair count and a dictionary of four features.
    raise NotImplementedError("calculate the four features")


def change(value,reference):
    # Return absolute percentage change or None for an undefined comparison.
    raise NotImplementedError("compare to the intact trace")


def summarize(values):
    # Return median, nearest-rank 90th percentile and maximum as a tuple.
    raise NotImplementedError("summarize matched masks")


def practice():
    matrix=((0,-1,0),(1,0,0),(0,0,1))
    assert turn(matrix,(3,4,0))==(-4,3,0)
    print("Quarter turn matches")
    data={0:(3,4,0),1:(0,0,0),2:(0,0,5)}
    n,pairs,f=describe(data,{1})
    assert (n,pairs)==(2,0) and f["step_rms"] is None
    assert f["peak"]==f["vector_rms"]==5 and math.isclose(f["x_rms"],math.sqrt(4.5))
    print("Gap and magnitude checks pass")
    assert change(3,4)==25 and change(3,0) is None
    assert summarize(list(range(1,21)))==(10.5,18,20)
    print("Comparison checks pass")
    print("Inputs:",len(read("traces.csv")),len(read("rotations.csv")),len(read("masks.csv")))
    print("Extend the script to the three motions, two channels and all masks.")


if __name__=="__main__":
    try:
        practice()
    except NotImplementedError as e:
        print("Next step:",e)
