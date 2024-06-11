
from ETL.etl import transform_problem_instance
from models.m001 import model_schedule, execute_model

if '__main__' == __name__:

    ## Loading instance
    test_schedule, _ = transform_problem_instance('./ETL/agh-fis-spr17.xml')
    
    print('Schedule instructors: ',len(test_schedule.instructors))
    print('Schedule classrooms: ',len(test_schedule.classrooms))
    print('Schedule timeslots: ',len(test_schedule.timeslots))
    print('Schedule sections: ',len(test_schedule.sections))
    print('Schedule courses: ',len(test_schedule.courses))

    ## Modeling schedule
    test_model = model_schedule(test_schedule)
    execute_model(test_model)
