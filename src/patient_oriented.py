from apriori_python import apriori
import pandas as pd
import json
import argparse
import ast
import time
import logging

# Setting logging configuration
logger = logging.getLogger('patient_oriented')
logger.setLevel(level=logging.DEBUG)
po = logging.StreamHandler()
po_formatter = logging.Formatter('%(asctime)s %(levelname)s - %(message)s', datefmt="%Y-%m-%d T %H:%M:%S")
po.setFormatter(po_formatter)
logger.addHandler(po)

import warnings
warnings.filterwarnings("ignore")

def support_count_lt(ant, cons, tg):
    """
    ant: tuple of X1...Xp-1, where Xi is an itemset (tuple)
    cons: Xp is an itemset (tuple)
    tg: list of time constraints, len(tg) == p-1
    returns: support count of X1->X2...->Xp with time constraints tg,
             list of time where Xp happens,
             list of time where X1 happens
    """
    if len(ant) == 1:
        s, lt2, ls2, time_gaps = support_lt(tuple(ant[0]), tuple(cons), tg[0])
    else:
        _, lt, ls2, time_gaps = support_count_lt(ant[0:-1], ant[-1], tg[0:-1])
        s = 0
        lt2 = []
        for tx in lt:
            ty = tx + tg[-1]
            if ty <= fin:
                if ty in dic:
                    if set(cons).issubset(set(dic[ty])):
                        s = s + 1
                        lt2.append(ty)
                        time_gaps.append(tg[-1])
    return s, lt2, ls2, time_gaps   

def support_count_lt_interval(ant, cons, T):
    """
    ant:  tuple of X1...Xp-1, where Xi is an itemset (tuple)
    cons: tuple of Xp is an itemset (tuple)
    T: list of intervals
    returns: support count of X1->(T1) X2->(T2) X3...->(Tp-1) Xp with time constraints over all Ti in T,
             list of time where Xp happens,
             list of time where X1 happens
             Function is broken once one support count is found because it's enough for patient oriented. 
    """
    if len(T) == 1: 
        start_time = set()
        lt = []
        ls = []
        t_gaps = []
        interval = T[0]
        for tc in range(interval[0], interval[1]+1):
            s, lt2, ls2, time_gaps = support_count_lt(ant, cons, tuple([tc]))
            lt.append(lt2)
            ls.append(ls2)
            t_gaps.append(time_gaps)
            start_time = start_time.union(ls2)
    else:
        _, time_gaps, lt2, ls2 = support_count_lt_interval(ant[0:-1], ant[-1], T[0:-1])
        start_time = set()
        lt = []
        ls = []
        t_gaps = []        
        interval = T[-1]
        for tc in range(interval[0], interval[1]+1):
            lt_aux = []
            ls_aux = []
            tt_gaps = []
            for i, tx in enumerate(lt2):
                for j, end_time in enumerate(tx):
                    ty = end_time + tc
                    if ty <= fin:
                        if ty in dic:
                            if set(cons).issubset(set(dic[ty])):
                                lt_aux.append(ty)
                                ls_aux.append(ls2[i][j])
                                tt_gaps.append(tc)
                                start_time = start_time.union([ls2[i][j]])
            lt.append(lt_aux)
            ls.append(ls_aux)
            t_gaps.append(tt_gaps)
        
    return len(start_time), t_gaps, lt, ls

def support_count_interval(ant, cons, T):
    return support_count_lt_interval(ant, cons, T)[0:2]

def support_lt(x, y, gap):
    """
    x: antecedent
    y: consequent
    gap: time distance
    returns: support count of x ->(gap) y, 
             list of time where y happens gap-time after x happens,
             list of time where x happens gap-time before y happens,
    """
    s = 0
    lt = []
    ls = []
    time_gaps = []
    for tx in dic.keys():
        ty = tx + gap
        if ty <= fin:
            if ty in dic:
                if set(y).issubset(set(dic[ty])) and set(x).issubset(set(dic[tx])):
                    s += 1
                    lt.append(ty)
                    ls.append(tx) 
                    time_gaps.append(gap)      
    return s, lt, ls, time_gaps

def build_row(r, sc, gg):
    'Function to process the values for the columns of the resulting dataframe'
    support_rule = sc[0]
    conf_rule = sc[1]
    lift = sc[2]
    lev = sc[3]
    rrc = sc[4]
    avg_gap = gg
    s = ""
    for x in r[:-1]:
        s += f'{x} -> '
    s += f'{r[-1]}'
    return s, support_rule, conf_rule, lift, lev, rrc, avg_gap  

def format_final_consequent(lst:list):
    'Function to select only cim10 instances from frequent Itemsets list' 
    final_list = []
    for tup in lst:
        presence = True
        for x in tup:
            if 'cim10' not in x:
                presence = False
        if presence: final_list.append(tup)
    return final_list

def checker_argparse(value) -> float:
    'Function to check the input range available for minSup and minConf [0-1]' 
    num = float(value)
    if num < 0.0 or num > 1.0:
        raise argparse.ArgumentTypeError('Invalid argument. Value should be between 0 and 1')
    return num       

###################################################################################################################

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("minSup", type=checker_argparse, help="Minimum support threshold the rules have to meet [0,1]")
    parser.add_argument("minConf", type=checker_argparse, help="Minimum confidence threshold the rules have to meet [0,1]")
    parser.add_argument("visits", type=str, help="Path of dataset where rules will be extracted")
    parser.add_argument("time_constraint", type=str, help="Time constraint rules")
    parser.add_argument("-all", nargs='?', const=True, default=False, help='Set whether to use only diagnoses as final consequents')
    parser.add_argument('-shortTerm', nargs='?', const=True, default=False, help='Use short term interesting diagnoses as final consequents')
    parser.add_argument('-midTerm', nargs='?', const=True, default=False, help='Use mid term interesting diagnoses as final consequents')
    parser.add_argument('-longTerm', nargs='?', const=True, default=False, help='Use long term interesting diagnoses as final consequents')
    args = parser.parse_args()

    logger.info('Starting Execution')
    start_time = time.time()
    df = pd.read_csv(args.visits)
    #df = pd.read_csv('./datasets/example2.csv') 
    df['Codes'].fillna('', inplace=True)

    # Setting minimum support and minimum confidence parameters
    minSup = args.minSup
    minConf = args.minConf
    
    time_param = ast.literal_eval(args.time_constraint)
    time_contraint = list(time_param)
    T = tuple(time_contraint)

    # Uploading dictionary {code: meaning}
    with open('./mappings/mapping_no-generalized.json', 'r') as rp:
        mappings_dic = json.load(rp)

    # Construction of a dictionary of dictionaries
    PATIENTS = df['Patient_ID'].unique().tolist()
    d_dicts = {}
    for p in PATIENTS:
        aux_df = df.loc[df['Patient_ID'] == p, ['Delta', 'Codes']]
        dic = aux_df.set_index('Delta').T.to_dict('records')[0]
        dic = {key: list(map(str.strip, value.split(','))) for key, value in dic.items()}
        d_dicts[p] = dic 
    logger.info('Dict of dicts generated')

    # Calculating patients that meet temporal conditions.
    logger.info('Getting patients that meet temporal condition (i.e. sum_t)')
    sum_t = 0
    for k in d_dicts.keys():
        dic = d_dicts[k]
        fin = max(dic.keys())
        sum_t_aux, _ = support_count_interval(tuple([() for i in range(len(T))]), (), tuple(T))
        if sum_t_aux > 0:
            sum_t += 1
            del dic
    logger.info(f'sum_t calculated = {sum_t} patients that meet temporal condition (out of total {len(PATIENTS)} patients)\n')

    ############################ Step 1 ############################

    logger.info('* Step 1 * Generating frequent itemsets F1, patient wise')
    #Current_sup = minSup * (sum_t / len(PATIENTS))
    Current_sup = 0.35 # Add to args
    itemsSet_patient_oriented = []
    for p in PATIENTS:
        aux_df = df.loc[df['Patient_ID'] == p, ['Delta', 'Codes']]
        itemSetList = []
        for code in aux_df['Codes'].tolist():
            aux_list = []
            for x in code.split(','):
                if x.strip() not in ['', 'cim10:C80']:
                    aux_list.append(x.strip())
            itemSetList.append(aux_list)
        flat_list = [item for sublist in itemSetList for item in sublist]
        itemsSet_patient_oriented.append(flat_list)
    freqItemSet, _ = apriori(itemsSet_patient_oriented, minSup=Current_sup , minConf = 1)
    if freqItemSet.get(1):freqItemSet[1].add(frozenset({''}))
    
    # convert freqItemSet into F1 (list of all surviving itemsets)
    F1 = []
    for k in freqItemSet.keys():
        lpk = []
        for r in freqItemSet[k]:
            lpk.append(tuple(sorted(r)))
        F1.extend(lpk)
    
    # items in freqItemSet that are diagnosis
    cim_as_consequent = False
    if args.all or args.shortTerm or args.midTerm or args.longTerm:
        cim_as_consequent = True
        with open("interesting_diagnoses.txt", "r") as int_diag:
            contents = int_diag.read()
            interesting_diagnoses = ast.literal_eval(contents)
        if args.longTerm: 
            F1_cim10 = interesting_diagnoses['longTerm']
            logger.info('Using longTerm interesting diagnoses as final consequents')
        elif args.midTerm: 
            F1_cim10 = interesting_diagnoses['midTerm']
            logger.info('Using midTerm interesting diagnoses as final consequents')
        elif args.shortTerm: 
            F1_cim10 = interesting_diagnoses['shortTerm']
            logger.info('Using shorTerm interesting diagnoses as final consequents')
        elif args.all: 
            F1_cim10 = format_final_consequent(F1)
            logger.info('Using only diagnoses in frequent itemsets (cim10) as final consequents')

    logger.info(f'Frequent Itemsets (F1) Calculated -> {len(F1)} Itemsets\n')

    ############################ Step 2 ############################
    logger.info('* Step 2 * Retrieving Temporal Association Rules')
    Fk_1 = F1
    if len(T) == 1 and cim_as_consequent: F1 = F1_cim10
    R = []
    F2 = []
    GAP = []
    R_GAP = []
    sup_conf = []
    k = 1
    h_t = sum_t
    ø_t_ø = 0
    counter_1 = 1
    logger.info(f'Getting patients that meet () -{T[0]}-> () condition')
    to_remove = []
    for key in d_dicts.keys():
        dic = d_dicts[key]
        fin = max(dic.keys())
        ø_t_ø_aux, _ = support_count_interval(tuple([()]), (), tuple([T[0]]))
        if ø_t_ø_aux > 0: 
            ø_t_ø += 1
        else:
            to_remove.append(key)
    # If patient does not meet condition, it won't meet it with extended time gaps
    for pat in to_remove: 
        del d_dicts[pat]
    logger.info(f'Evaluating temporal association rules')
    for x in Fk_1:
        print(f'Evaluating {counter_1} out of {len(Fk_1)} items. State: {counter_1/len(Fk_1)*100:.2f}%', end='\r')
        x_t_ø = 0
        for key in d_dicts.keys():
            dic = d_dicts[key]
            fin = max(dic.keys())
            x_t_ø_aux, _ = support_count_interval(tuple([(x)]), (), tuple([T[0]]))
            if  x_t_ø_aux > 0: x_t_ø += 1
        # If support of antecedent is 0 or lower than minSup, the rules derived won't surpass the thresholds
        if x_t_ø != 0 and x_t_ø/ø_t_ø >= minSup:
            for y in F1:
                x_t_y = 0
                gaps_list = []
                for key in d_dicts.keys():
                    dic = d_dicts[key]
                    fin = max(dic.keys())
                    x_t_y_aux, gaps = support_count_interval(tuple([(x)]), (y), tuple([T[0]]))
                    if x_t_y_aux > 0: 
                        x_t_y += 1
                        gaps = [x for x in gaps if x]
                        gaps2 = [item for sublist in gaps for item in sublist]
                        gaps_list.append([sum(gaps2)/len(gaps2)])
                if h_t != 0:
                    sr = x_t_y / ø_t_ø 
                    if sr >= minSup*(h_t/ø_t_ø):
                        gaps_rule = [item for sublist in gaps_list for item in sublist]
                        avg_gap = sum(gaps_rule) / len(gaps_rule)
                        F2.append((x,y))
                        GAP.append(avg_gap)
                        cr = x_t_y / x_t_ø
                        if cr >= minConf and sr >= minSup:
                            ø_t_y = 0
                            for key in d_dicts.keys():
                                dic = d_dicts[key]
                                fin = max(dic.keys())
                                ø_t_y_aux, _ = support_count_interval(tuple([()]), (y), tuple([T[0]]))
                                if ø_t_y_aux > 0: ø_t_y += 1
                            lift, leverage, rrc = (0,0,0)
                            if ø_t_y > 0: 
                                lift = x_t_y / (x_t_ø*ø_t_y)
                                leverage = (x_t_y/ø_t_ø) - ((x_t_ø/ø_t_ø)*(ø_t_y/ø_t_ø))
                                rrc = x_t_y/ø_t_y
                            R.append((x,y))
                            R_GAP.append(round(avg_gap,2))
                            sup_conf.append((sr, cr, lift, leverage, rrc))
        counter_1 += 1
    
    logger.info(f'Temporal association rules evaluated with k={k}\n')
    k = 2
                    
    Fk_1 = F2
    gap_k = GAP
    while len(Fk_1) > 0 and k <= len(T):
        logger.info(f'Getting patients that meet () -{T[:k]}-> () condition')
        if k == len(T) and cim_as_consequent: F1 = F1_cim10
        ø_t_ø = 0
        to_remove = []
        for key in d_dicts.keys():
            dic = d_dicts[key]
            fin = max(dic.keys())
            ø_t_ø_aux, _ = support_count_interval(tuple([() for i in range(len(T[:k]))]), (), tuple(T[:k]))
            if ø_t_ø_aux > 0:
                 ø_t_ø += 1 
            else: 
                to_remove.append(key)
        # if patient does not meet condition, it won't meet it with extended time gaps
        for pat in to_remove:
            del d_dicts[pat]
        Fk = []
        gap_kk = []
        counter_2 = 1
        logger.info(f'Evaluating temporal association rules')
        for x,g in zip(Fk_1, gap_k):
            print(f'Evaluating {counter_2} out of {len(Fk_1)} items. State: {counter_2/len(Fk_1)*100:.2f}%', end='\r')
            x_t_ø = 0
            for key in d_dicts.keys():
                dic = d_dicts[key]
                fin = max(dic.keys())
                x_t_ø_aux, _ = support_count_interval(tuple((x)), (), tuple(T[:k]))
                if x_t_ø_aux > 0: x_t_ø += 1
            # If support of antecedent is 0 or lower than minSup, the rules derived won't surpass the thresholds
            if x_t_ø != 0 and x_t_ø/ø_t_ø >= minSup:
                for y in F1:
                    x_t_y = 0
                    gap_list = []
                    for key in d_dicts.keys():
                        dic = d_dicts[key]
                        fin = max(dic.keys())
                        x_t_y_aux, gaps = support_count_interval(tuple((x)), (y), tuple(T[:k]))
                        if x_t_y_aux > 0: 
                            x_t_y += 1
                            gaps = [x for x in gaps if x]
                            gaps2 = [item for sublist in gaps for item in sublist]
                            gaps_list.append([sum(gaps2)/len(gaps2)])
                    sr = x_t_y / ø_t_ø 
                    assert sr <= 1.0
                    if minSup * (sum_t/ø_t_ø) <= sr:
                        Fk.append(tuple(list(x) + [y]))
                        gaps_rule = [item for sublist in gaps_list for item in sublist]
                        avg_gap = sum(gaps_rule) / len(gaps_rule)
                        gap_k.append([g,avg_gap])
                        #gap_k.append(tuple(list(g)+[avg_gap]))
                    if sr >= minSup and (x_t_y/x_t_ø) >= minConf:
                        ø_t_y = 0
                        for key in d_dicts.keys():
                            dic = d_dicts[key]
                            fin = max(dic.keys())
                            ø_t_y_aux, _ = support_count_interval(tuple([() for i in range(len(T[:k]))]), (y), tuple(T[:k]))
                            if ø_t_y_aux > 0: ø_t_y += 1
                        lift, leverage, rrc = (0,0,0)
                        if ø_t_y > 0: 
                                lift = x_t_y / (x_t_ø*ø_t_y)
                                leverage = (x_t_y/ø_t_ø) - ((x_t_ø/ø_t_ø)*(ø_t_y/ø_t_ø))
                                rrc = x_t_y/ø_t_y
                        R.append(tuple(list(x) + [y]))
                        R_GAP.append([g] + [avg_gap])

                        sup_conf.append((sr, cr, lift, leverage, rrc))
            counter_2 += 1
        
        logger.info(f'Temporal association rules evaluated with k={k}\n')
        k += 1
        Fk_1 = Fk

    ####################### Output generation #########################    
    logger.info('Building resulting DataFrame with temporal association rules')
    logger.info(f"MinSup = {minSup:.2%}\t MinConf = {minConf:.2%}\t T = {T}")
    output_lst = []
    for r,sc,gg in zip(R, sup_conf, R_GAP):
        rule, supp_r, conf_r, lift, leverage, rrc, avg_gap = build_row(r, sc, gg)
        output_lst.append(
        {
            'rule': rule,
            'support': round(supp_r,5),
            'confidence': round(conf_r,5),
            'lift': round(lift,5),
            'leverage': round(leverage,5),
            'ruleRespectConsequent': round(rrc,5),
            'average_gap': avg_gap
        }
    )
    df_output = pd.DataFrame(output_lst)
    if not df_output.empty:
        df_output['rule_translated'] = df_output['rule'].replace(mappings_dic, regex=True)
        df_output = df_output[['rule', 'rule_translated', 'support', 'confidence', 'lift', 'leverage', 'ruleRespectConsequent', 'average_gap']]
    print(df_output)
    logger.info(f"Total Execution Time: {(time.time() - start_time)/60:.2f} minutes")
    df_output.to_csv(f'./patient_oriented_outputs/{minSup}-{minConf}-{T}.csv',index=False)