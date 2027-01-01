"""Generate fictional denied records to standard output."""
import csv
import random
import sys


def records():
    rng = random.Random(11007001)
    for i in range(360):
        category, low, high, minimum, maximum, success = [
            ('coding',200,600,5,25,80), ('documents',300,800,10,50,65),
            ('eligibility',450,1000,25,65,70)][i%3]
        yield [f'C{i+1:03}',1+i//4,category,rng.randint(low,high),
               rng.randint(minimum,maximum),int(rng.randint(1,100)<=success)]


if __name__=='__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('claim day group amount delay success'.split())
    writer.writerows(records())
