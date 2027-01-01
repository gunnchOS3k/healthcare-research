"""Fictional request-log fixture. Write to standard output for comparison."""
import csv
import sys


def fixtures():
    yield ['request','month','week','position','switch','attend','can_refill']
    week = 0
    for month, demand in enumerate([22,23,24,26,28,30,35,27,24,32,36,31],1):
        for _ in range(5 if month%3 == 0 else 4):
            week += 1
            for i in range(1,demand+1):
                move = int((i+week)%5==0)
                yield [f'W{week:02}R{i:02}',month,week,i,move,int((2*week+i)%9!=0),
                       int(move and i%2==0)]


if __name__=='__main__':
    csv.writer(sys.stdout,lineterminator='\n').writerows(fixtures())
