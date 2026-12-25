from laboratoire import calc
import sys
if __name__=='__main__':
    view,=sys.argv[1:]
    if view not in list('abcde'):raise ValueError
    calc('C06'+view,range(1601,1613),['S0','direct','veto','double','distinct','apparie'],
        'stress6'+view.upper(),phases=['commun','sans'],modes=['identite','famille'],size=20)
