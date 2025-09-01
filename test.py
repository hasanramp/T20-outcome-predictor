import csv

with open("t20s_male_csv2/1439903.csv", "r") as f:
    reader = csv.DictReader(f)
    for line in reader:
        if line['wicket_type'] == '':
            print("reached here")