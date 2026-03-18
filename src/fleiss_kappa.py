#!/usr/bin/env python
# coding: utf-8

import sys
import os
import argparse
import numpy as np
import pandas as pd
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
pd.set_option('display.max_colwidth', 199)

parser = argparse.ArgumentParser(
    description="Compute Fleiss' Kappa inter-rater agreement on physician rule evaluations."
)
parser.add_argument("filepath", type=str,
    help="Path to the .xlsx physician evaluation file")
parser.add_argument("--sheet", type=str, default="Paquets",
    help="Sheet name in the Excel file (default: 'Paquets')")
parser.add_argument("--columns", type=str, default="A:P",
    help="Column range to read (default: 'A:P')")
args = parser.parse_args()

## Load excel file
fileName = os.path.basename(args.filepath)
sheet = args.sheet
columns = args.columns

df = pd.read_excel(args.filepath, engine='openpyxl', sheet_name=sheet, keep_default_na=False, usecols=columns)


print("\nFile : ", fileName)
print("\n  initial length (file): ", len(df))


#drop empty rows
ar = np.where(df['Codis Antecedent'] == '')
df.drop(df.loc[ar].index, inplace=True)
print("  empty rows: ", len(ar), "final length (number of rules): ", len(df))

#print first and last rows
#print('First row: \n', df.iloc[0])
#print('Last row: \n', df.iloc[-1])
#print()

print('\n  Column names:', df.columns)

df2 = df[['Antecedent', 'Consequent', 'Correctesa (David)', 'Correctesa (Lluís)', 'Correctesa (Víctor)',
       'CORRECTESA CONSENS',
       'Rellevància Clínica (David)', 'Rellevància Clínica (Lluís)',
       'Rellevància Clínica (Víctor)', 'CONSENS RELLEVÀNCIA CLÍNICA']]


#print('\nDataframe 2 (some columns selected)', df2)


#print('\nCorrectesa (David) for the first rule:', df2.iloc[0]['Correctesa (David)'])


Correctesa_values = np.unique(df2[['Correctesa (David)','Correctesa (Lluís)', 'Correctesa (Víctor)']].values.flatten())
print('\n  Correctesa_values:', Correctesa_values)


Rellevancia_clinica_values = np.unique(df2[['Rellevància Clínica (David)', 'Rellevància Clínica (Lluís)',
       'Rellevància Clínica (Víctor)']].values.flatten())
print('\n  Rellevancia_clinica_values:', Rellevancia_clinica_values)


##################################################################
### code extracted from
### https://gist.github.com/awni/4ed15dfcfd000bcc4fb0f4e4ee30a6a0
import numpy as np

def fleiss_kappa(ratings):
    """
    Args:
        ratings: An N x R numpy array. N is the number of
            samples and R is the number of reviewers. Each
            entry (n, r) is the category assigned to example
            n by reviewer r.
    Returns:
        Fleiss' kappa score.
    https://en.wikipedia.org/wiki/Fleiss%27_kappa
    """
    N, R = ratings.shape
    NR =  N * R
    categories = set(ratings.ravel().tolist())
    P_example = -np.full(N, R)
    p_class = 0.0
    for c in categories:
        c_sum = np.sum(ratings == c, axis=1)
        P_example += c_sum**2
        p_class += (np.sum(c_sum) / float(NR)) ** 2
    P_example = np.sum(P_example) / float(NR * (R-1))
    k = (P_example - p_class) / (1 - p_class)
    return k

##################################################################

# Compute Fleiss' kappa for dataframe df2

print("\n  Filename: ", fileName)

ratings = df2[['Correctesa (David)','Correctesa (Lluís)', 'Correctesa (Víctor)']].to_numpy()
fkappa = fleiss_kappa(ratings)
print("\n    Fleiss' kappa Correctesa = {:.3f}".format(fkappa))


ratings = df2[['Rellevància Clínica (David)', 'Rellevància Clínica (Lluís)',
       'Rellevància Clínica (Víctor)']].to_numpy()
fkappa = fleiss_kappa(ratings)
print("\n    Fleiss' kappa Rellevancia Clínica= {:.3f}".format(fkappa))