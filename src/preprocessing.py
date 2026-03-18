import ast
import unidecode
from nltk.tokenize import word_tokenize
import string
import Levenshtein as lev
import pandas as pd


def extract_multiple_fields(col, s):
    """Extract values for a specific field from nested dictionaries in a DataFrame cell.

    Args:
        col: Column value containing a string representation of a list of dicts.
        s: Key of the dictionary to access.

    Returns:
        List of values for the specified field.
    """
    aux_list = []
    for i in ast.literal_eval(col):
        try:
            aux_list.append(i[s])
        except:
            aux_list = [None]
    return aux_list


def remove_cert_tiempo_values(field, df):
    """Remove entries where certainty is 'N' or tiempo is 'P'.

    Removes the corresponding elements from all parallel list fields
    of the property (code, raw_text, text, tiempo, cert).

    Args:
        field: Property name prefix (e.g. 'Diagnostic', 'Drug', 'Simpt_Sign').
        df: DataFrame to modify in-place.
    """
    def indices(lst, element):
        """Get all indices where element is located in lst."""
        result = []
        offset = -1
        while True:
            try:
                offset = lst.index(element, offset+1)
            except ValueError:
                return result
            result.append(offset)

    for x, w in df.iterrows():
        lst_cert = w[f'{field}_cert']
        lst_code = w[f'{field}_code']
        lst_raw = w[f'{field}_raw_text']
        lst_text = w[f'{field}_text']
        lst_time = w[f'{field}_tiempo']
        idxs_cert_n = indices(lst_cert, 'N')
        for i in idxs_cert_n[::-1]:
            del lst_cert[i]
            del lst_code[i]
            del lst_raw[i]
            del lst_text[i]
            del lst_time[i]
        lst_tiempo = w[f'{field}_tiempo']
        idxs_tiempo = indices(lst_tiempo, 'P')
        for i in idxs_tiempo[::-1]:
            del lst_cert[i]
            del lst_code[i]
            del lst_raw[i]
            del lst_text[i]
            del lst_time[i]


def string_processing(lst):
    """Normalize text: lowercase, remove diacritics, punctuation, and stopwords.

    Args:
        lst: List of strings to process.

    Returns:
        List of processed strings.
    """
    stop_sp = ['ni', 'la', 'le', 'un', 'ha', 'yo', 'y', 'de', 'su', 'una', 'a', 'el', 'con', 'las', 'por', 'del', 'en', 'les', 'se', 'es', 'al', 'otra']
    stop_ca = ['als', 'cada', 'i', 'unes', 'uns', 'amb', 'seu', 'seva', 'per']
    stop_words = stop_sp + stop_ca
    lst_aux = [unidecode.unidecode(x) for x in lst]
    for str in string.punctuation:
        lst_aux = [x.replace(str, '') for x in lst_aux]
    aux_lst = []
    for i in lst_aux:
        text_tokens = word_tokenize(i)
        tokens_without_sw = [word for word in text_tokens if not word in stop_words]
        aux_lst.append((" ").join(tokens_without_sw))
    return aux_lst


def get_levenshtein_dist(col, thres, df):
    """Find pairs of similar words within a Levenshtein distance threshold.

    Args:
        col: Column name containing lists of strings.
        thres: Maximum Levenshtein distance to consider words as similar.
        df: DataFrame to extract values from.

    Returns:
        Dictionary mapping similar words to their canonical form.
    """
    raw_diag_text = list(set(list(pd.Series([x for item in df[col] for x in item]))))
    sr_dict = dict()
    for i in range(len(raw_diag_text)):
                for j in range(len(raw_diag_text)):
                    if (i < j):
                        distance = lev.distance(raw_diag_text[i], raw_diag_text[j])
                        if (0 < distance <= thres and len(raw_diag_text[i]) > 3 and len(raw_diag_text[j]) > 3):
                            sr_dict[raw_diag_text[j]] = raw_diag_text[i]
    return sr_dict


def lev_distances_change(lst, dic):
    """Apply correction dictionary to replace similar words.

    Args:
        lst: List of strings to correct.
        dic: Dictionary mapping wrong values to corrected values.

    Returns:
        List with corrected values.
    """
    aux_lst = []
    for i in lst:
        try:
            new_value = dic[i]
            aux_lst.append(new_value)
        except:
            aux_lst.append(i)
    return aux_lst
