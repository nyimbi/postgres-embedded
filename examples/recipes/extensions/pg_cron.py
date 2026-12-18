"""pg_cron: run SQL on a timetable, inside the server.

Use it for housekeeping that must happen on schedule without an external
cron host: nightly vacuum, partition maintenance, a materialized view refresh.
Its scheduler lives in one database (cron.database_name, 'postgres' by default),
so the extension is created there and jobs for other databases are created with
cron.schedule_in_database.

The job below is scheduled for 1 January only, and is removed again before the
recipe returns. The shared server keeps no schedule from this recipe.
"""

PRELOAD = ['pg_cron']


def run(pg, database):
    pg.create_extension('pg_cron')
    job = 'recipe_cron_probe'
    jobid = pg.rows("select cron.schedule_in_database(:'job', '0 3 1 1 *', 'select 1', :'db') as jobid",
                    variables={'job': job, 'db': database})[0]['jobid']
    try:
        jobs = pg.rows("select jobid, database, schedule from cron.job where jobname = :'job'",
                       variables={'job': job})
        assert jobs == [{'jobid': jobid, 'database': database, 'schedule': '0 3 1 1 *'}], jobs
    finally:
        pg.rows('select cron.unschedule(:\'job\') as removed', variables={'job': job})
    return jobid
