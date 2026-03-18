import pandas as pd
from cie.cie10 import CIECodes


def generalize_cim(lst, level):
    """Generalize CIM-10 codes to a desired hierarchy level.

    Args:
        lst: List of CIM-10 codes (prefixed with 'cim10:').
        level: Target hierarchy level to generalize to.

    Returns:
        List of generalized CIM-10 codes.
    """
    aux_list = []
    for code in lst:
        code = code[6:]
        try:
            codeInfo = CIECodes().info(code=code)
            codeLevel = codeInfo['level']
            while codeLevel > level:
                    code = codeInfo['depends_on']
                    codeInfo = CIECodes().info(code=code)
                    codeLevel = codeInfo['level']
            aux_list.append(f'cim10:{code}')
        except:
            aux_list.append(f'cim10:{code}')
    return aux_list


def generalize_atc(lst, cut):
    """Generalize ATC-7 codes by truncating to a desired length.

    Args:
        lst: List of ATC codes.
        cut: Position to cut the code string at.

    Returns:
        List of truncated ATC codes.
    """
    aux_list = []
    for code in lst:
        try:
            aux_list.append(code[:cut])
        except:
            aux_list.append(code)
    return aux_list


def df_counts(col, df, top=10):
    """Compute value counts and percentages for a list-valued column.

    Args:
        col: Column name containing lists of values.
        df: DataFrame to operate on.
        top: Number of top entries to return.

    Returns:
        DataFrame with count and percentage columns.
    """
    count = pd.Series([x for item in df[col] for x in item]).value_counts()
    count_pct = pd.Series([x for item in df[col] for x in item]).value_counts(normalize=True) * 100
    return pd.DataFrame(dict(count=count, count_pct=count_pct)).reset_index().head(top)
