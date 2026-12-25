from laboratoire import calc
import sys
if __name__=='__main__':
    view,=sys.argv[1:]
    if view not in list('abcd'):raise ValueError
    calc('C05'+view,range(1501,1513),['S0','preuve','direct','veto','double'],
        'stress'+view.upper(),modes=['identite','micro','famille','doux'],size=8)
