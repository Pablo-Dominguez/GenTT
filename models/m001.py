
import os
import re
from datetime import datetime
from pathlib import Path
from custom_schedule.schedule import Schedule
from math import sqrt, ceil
import numpy as np
import gurobipy as gp
from gurobipy import GRB

def model_schedule(schedule: Schedule):

    j_values = range(len(schedule.instructors))
    k_values = range(len(schedule.timeslots))
    l_values = range(len(schedule.sections))

    if len(l_values) >= len(k_values):
        print('Warning! More sections that slots found. Trimming sections @ 0.8')
        l_values = range(int(0.8*len(k_values)))

    # Create model object
    model = gp.Model(f"{j_values.__len__()}-{k_values.__len__()}-{l_values.__len__()}-{schedule.seed}_{schedule.uuid}")

    # Create variables using list comprehensions
    x = model.addVars(list(j_values), list(k_values), list(l_values), vtype = GRB.BINARY , name ="x")
    
    # Update the model to include the variables
    model.update()

    ## Set objective
    goal = gp.quicksum(x)
    model.setObjective(goal, GRB.MINIMIZE)

    ## Set constraints

    ## (1)
    model.addConstr((gp.quicksum(x[j,k,l] for j in j_values for k in k_values for l in l_values)) == len(schedule.sections), name='c1')
    ## (2)
    model.addConstrs(((gp.quicksum(x[j,k,l] for j in j_values for k in k_values)) == 1 for l in l_values), name='c2')
    ## (3)
    model.addConstrs(((gp.quicksum(x[j,k,l] for j in j_values for l in l_values)) <= 1 for k in k_values), name='c3')
    ## (4)
    model.addConstrs(((gp.quicksum(x[j,k,l] for l in l_values)) <= 1 for j in j_values for k in k_values), name='c4')
    ## (5)
    model.addConstrs(((gp.quicksum(schedule.sections[l].course.credit_units * x[j,k,l] for k in k_values for l in l_values)) <= schedule.instructors[j].max_units for j in j_values), name='c5')


    return model

def execute_model(model):
    """
    This function runs and stores the model for the given instance. Loads solutions first if found.
    """
    if not Path('./cached_models/').exists():
        Path('./cached_models').mkdir()
    model.write(f"cached_models/model_{model.ModelName}.lp")
    if f'model_{model.ModelName}.sol' in os.listdir('cached_models/'):
        model.read(f"cached_models/model_{model.ModelName}.sol")
        model.setParam( 'OutputFlag', False )
        print('Model solutions found. Loading...')
        # Evaluating model. Loading solutions just makes thing way quicker, but needs to be done anyway.
        print('Evaluating model...')
        model.optimize()
        model.setParam( 'OutputFlag', True )
    else:
        print('Evaluating model...')
        model.optimize()
        if model.status != GRB.INFEASIBLE:
            model.write(f"cached_models/model_{model.ModelName}.sol")


def parse_sols_ind(nz_values):
    output_list = []
    for key in nz_values.keys():
        inds = re.findall(r'\d+', key)
        inds = [int(x) for x in inds]
        output_list.append(inds)
    return output_list
        