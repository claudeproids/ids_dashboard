import sys, openpyxl
ws = openpyxl.load_workbook(sys.argv[1], read_only=True).worksheets[0]
for i, r in enumerate(ws.iter_rows(values_only=True), 1):
    if i > 360:
        vals = [x for x in r if x is not None]
        if vals: print(i, vals[:3])
