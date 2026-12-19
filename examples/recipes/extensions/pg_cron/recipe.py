"""pg_cron: run SQL on a timetable, inside the server.

Schedules one job that runs in the recipe's database, checks the schedule row,
and removes the job again. The walkthrough is in README.md.
"""

import postgres_embedded

# pg_cron must be loaded when the server starts, so the harness passes it in
# shared_preload_libraries.
PRELOAD = ['pg_cron']


def run(pg, database):
    database = str(database)   # accepts a Database or its name

    # Step 1. Load the extension. It is created with no database argument, so it
    # goes into the scheduler database, which is postgres by default. pg_cron
    # keeps its schedule in that one database.
    pg.create_extension('pg_cron')
    job = 'recipe_cron_probe'

    # Step 2. Schedule the job with cron.schedule_in_database(job_name, schedule,
    # command, database). The schedule is a cron expression with five fields:
    # minute, hour, day of month, month, day of week. '0 3 1 1 *' means 03:00 on
    # 1 January. The command is select 1, which does nothing, and the job runs in
    # the recipe's own database. The function returns the new job's id.
    jobid = pg.rows("select cron.schedule_in_database(:'job', '0 3 1 1 *', 'select 1', :'db') as jobid",
                    variables={'job': job, 'db': database})[0]['jobid']
    try:
        # Step 3. Read the job back from cron.job, which is pg_cron's table of
        # scheduled jobs, and check that the id, database and schedule match what
        # was passed in. The text after the comma in the assert is the failure
        # message, so a mismatch prints the rows that were found.
        jobs = pg.rows("select jobid, database, schedule from cron.job where jobname = :'job'",
                       variables={'job': job})
        assert jobs == [{'jobid': jobid, 'database': database, 'schedule': '0 3 1 1 *'}], jobs
    finally:
        # Step 4. Remove the job even when the assert fails, so the server keeps no
        # schedule from this recipe. cron.unschedule takes the job name.
        pg.rows('select cron.unschedule(:\'job\') as removed', variables={'job': job})
    return jobid


if __name__ == '__main__':
    import platform

    _skip = (globals().get('SKIP_ON') or {}).get(platform.system())
    if _skip:
        print(f'skipped: {_skip}')
    else:
        with postgres_embedded.get_server(preload=globals().get('PRELOAD'),
                                          config=globals().get('CONFIG')) as pg:
            with pg.new_database(prefix='recipe') as database:
                run(pg, database)
                print('recipe ok')
