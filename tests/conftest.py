import os

# The application builds settings and a pool at import time. Tests override the
# repository factories explicitly and use a different database for every test.
os.environ["POSTGRES"] = '{"host":"127.0.0.1","port":1,"database":"unused","username":"unused","password":"unused"}'
os.environ["JIRA"] = '{"email":"planner@example.com","api_url":"https://jira.example.com/","api_token":"sample","api_version":3}'
os.environ["APP_URL"] = "https://planner.example.com"

pytest_plugins = ("tests.fixtures.postgres", "tests.fixtures.domain")
