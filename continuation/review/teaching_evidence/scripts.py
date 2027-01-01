"""Prepare matched, illustrative response scripts without answers in the learner file."""
from itertools import product
import csv
import io
from pathlib import Path

DEFECTS = ('clean','gap','initial_swap','old_gain','updated_swap','duration')
CODES = ('N7','T2','W8','F4','P1','L3','X4','R2','M9','C3','Z6','G7',
         'R9','F1','Q4','K5','A9','B3','D4','T6','H1','L9','J8','Y2')


def pair(order,gain,cost):
    a = f'evening gain {gain}'
    b = f'daytime cost {cost}'
    return ' and '.join([a,b] if order=='gain' else [b,a])


def examples():
    for code,(choice,order,defect) in zip(CODES,product(('hold','trial'),('gain','cost'),DEFECTS)):
        action = 'Keep staffing to protect daytime access.' if choice=='hold' else 'Try reassignment to improve evening access.'
        revised = 'Keep staffing for both days.' if choice=='hold' else 'Return to baseline after tomorrow.'
        gap = 2 if defect=='gap' else 6
        initial = (5,4) if defect=='initial_swap' else (4,5)
        update = (5,3) if defect=='updated_swap' else ((4,5) if defect=='old_gain' else (3,5))
        days = 2 if defect=='duration' else 1
        first = f'{action} Evening gap {gap}. Initial {pair(order,*initial)}.'
        second = f'{revised} Updated {pair(order,*update)}. Funded days {days}.'
        yield code,choice,order,defect,first,second


def blind():
    f = io.StringIO()
    w = csv.writer(f,lineterminator='\n')
    w.writerow(('id','first','update'))
    w.writerows(sorted((k,a,b) for k,_,_,_,a,b in examples()))
    return f.getvalue().encode()


if __name__=='__main__':
    path = Path(__file__).resolve().parent/'stimuli.csv'
    with path.open('xb') as stream:
        stream.write(blind())
