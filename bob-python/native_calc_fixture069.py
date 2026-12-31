from native_calc069 import parse_formula
FORMULA1="stawka razy dni + kaucja"
FORMULA2="(cena minus rabat) przez sztuki"
FORMULA3="(metr * metr + zapas) / 3"
SPECS=[parse_formula(FORMULA1),parse_formula(FORMULA2)]
# Independent expected values, including decimal and repeated-variable arithmetic.
CASES=[(FORMULA1,["12.50","3","7"],"44.5"),(FORMULA1,["0,1","3","0,2"],"0.5"),(FORMULA2,["10","2","4"],"2"),(FORMULA2,["1","0","3"],"0.333333"),(FORMULA3,["2.5","0.5"],"2.25"),(FORMULA3,["2","0"],"1.333333")]
