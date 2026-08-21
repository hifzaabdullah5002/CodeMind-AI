"""
Builds the error-message dataset used to train the classifier.

Real error messages across these 6 categories follow well-known, recurring
patterns (a compileDebugKotlin failure looks like a compileDebugKotlin
failure whether it happened today or two years ago). This script encodes
those real patterns as templates and fills them with varied realistic
values (file names, table names, versions, etc.) so the dataset is large
and varied without being random noise -- every generated message is a
realistic instance of a message you'd actually see from that tool.

    python backend/ml/data/generate_dataset.py
"""

import csv
import random
from pathlib import Path

random.seed(42)

OUT_PATH = Path(__file__).resolve().parent / "error_dataset.csv"

FILES = ["main.py", "app.py", "utils.py", "models.py", "views.py", "auth.py",
         "database.py", "server.py", "config.py", "handlers.py"]
DART_FILES = ["main.dart", "home_screen.dart", "login_page.dart", "app_state.dart",
              "widgets.dart", "api_service.dart", "user_model.dart", "chat_screen.dart"]
TABLES = ["users", "orders", "products", "sessions", "payments", "accounts",
          "transactions", "logs", "customers", "inventory"]
COLUMNS = ["user_id", "email", "created_at", "status", "amount", "name",
           "order_id", "token", "role", "price"]
BRANCHES = ["main", "develop", "feature/login", "feature/payments", "bugfix/api-timeout",
            "release/v2", "hotfix/crash", "feature/dark-mode"]
REPOS = ["origin/main", "upstream/develop", "origin/feature-branch"]
URLS = ["https://github.com/user/repo.git", "https://api.example.com/v1/users",
        "https://github.com/team/project.git"]
ENDPOINTS = ["/api/v1/users", "/api/orders", "/api/auth/login", "/api/products/search",
             "/api/payments/create", "/api/v2/reports"]
WIDGETS = ["LoginPage", "HomeScreen", "ChatBubble", "UserCard", "ProductList",
           "ProfileAvatar", "CustomButton", "AppDrawer"]
PY_MODULES = ["requests", "pandas", "numpy", "flask", "django", "sqlalchemy",
              "pytest", "yaml", "boto3", "redis"]
GRADLE_LIBS = ["com.android.tools.build:gradle:7.4.2", "androidx.core:core-ktx:1.9.0",
               "com.google.firebase:firebase-auth:22.1.0", "org.jetbrains.kotlin:kotlin-stdlib:1.8.0",
               "com.google.android.material:material:1.9.0", "androidx.appcompat:appcompat:1.6.1",
               "com.squareup.retrofit2:retrofit:2.9.0", "io.flutter:flutter_embedding:1.0.0"]
GRADLE_TASKS = ["compileDebugKotlin", "compileReleaseJavaWithJavac", "mergeDebugResources",
                "assembleDebug", "assembleRelease", "processDebugResources", "lintVitalRelease",
                "kaptDebugKotlin", "mergeReleaseResources", "packageDebug", "dexBuilderDebug",
                "compileFlutterBuildDebug"]
GRADLE_VERSIONS = ["6.9", "7.0", "7.2", "7.5", "8.0", "8.1"]

TEMPLATES = {
    "Flutter Error": [
        "RenderFlex overflowed by {n} pixels on the bottom.",
        "The following NoSuchMethodError was thrown building {widget}: Null check operator used on a null value.",
        "type 'String' is not a subtype of type 'int' in type cast, thrown in {widget}",
        "setState() called after dispose(): {widget} widget",
        "The method 'toString' was called on null. Receiver: null, tried calling: toString()",
        "Vertical viewport was given unbounded height inside {widget}.",
        "Failed assertion: line {n} pos {n2}: 'child != null': is not true.",
        "LateInitializationError: Field '_controller' has not been initialized.",
        "Unhandled Exception: type 'Null' is not a subtype of type 'String' in {widget}",
        "The getter 'data' was called on null in {dartfile}.",
        "Bad state: Stream has already been listened to.",
        "PlatformException(PERMISSION_DENIED, User denied permission, null, null)",
        "MissingPluginException(No implementation found for method getPlatformVersion on channel device_info)",
        "Navigator operation requested with a context that does not include a Navigator, in {widget}.",
        "setState() or markNeedsBuild() called during build, thrown in {widget}.",
        "RangeError (index): Invalid value: Valid value range is empty: 0, in {dartfile}",
        "A RenderFlex overflowed by {n} pixels on the right in {widget}.",
        "Class '{widget}' has no instance getter 'length'.",
        "Assertion failed: 'items.isNotEmpty' in {dartfile} line {n}",
        "FormatException: Unexpected character at offset {n} while parsing JSON in {dartfile}",
    ],
    "Python Error": [
        'Traceback (most recent call last):\n  File "{pyfile}", line {n}, in <module>\nTypeError: unsupported operand type(s) for +: \'int\' and \'str\'',
        "IndentationError: unexpected indent in {pyfile} at line {n}",
        "KeyError: '{col}' when accessing dict in {pyfile}",
        "AttributeError: 'NoneType' object has no attribute '{col}' in {pyfile}",
        "ModuleNotFoundError: No module named '{module}'",
        "ValueError: invalid literal for int() with base 10: 'abc' in {pyfile}",
        "ZeroDivisionError: division by zero in {pyfile} line {n}",
        "IndexError: list index out of range in {pyfile}",
        "NameError: name '{col}' is not defined",
        "ImportError: cannot import name 'app' from '{module}'",
        "RecursionError: maximum recursion depth exceeded in {pyfile}",
        "FileNotFoundError: [Errno 2] No such file or directory: '{pyfile}'",
        "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position {n}",
        "TypeError: '{module}' object is not callable in {pyfile}",
        "AssertionError: expected {n} but got {n2} in {pyfile}",
        "json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)",
        "AttributeError: module '{module}' has no attribute 'run'",
        "TypeError: __init__() missing 1 required positional argument: 'request'",
        "ConnectionRefusedError: [Errno 111] Connection refused, raised in {pyfile}",
        "PermissionError: [Errno 13] Permission denied: '{pyfile}'",
    ],
    "SQL Error": [
        "ERROR 1064 (42000): You have an error in your SQL syntax near 'FROM {table}'",
        "ERROR 1146 (42S02): Table '{table}' doesn't exist",
        "ERROR 1054 (42S22): Unknown column '{col}' in 'field list'",
        "ERROR 1062 (23000): Duplicate entry for key '{col}' in table {table}",
        "ERROR 1452: Cannot add or update a child row: a foreign key constraint fails on {table}",
        'psycopg2.errors.UndefinedTable: relation "{table}" does not exist',
        "OperationalError: (sqlite3.OperationalError) no such table: {table}",
        "IntegrityError: NOT NULL constraint failed: {table}.{col}",
        'pyodbc.ProgrammingError: (\'42S02\', "[42S02] Invalid object name \'{table}\'")',
        "django.db.utils.ProgrammingError: column {table}.{col} does not exist",
        "SQLSTATE[HY000] [2002] Connection refused connecting to database",
        "Deadlock found when trying to get lock on table {table}; try restarting transaction",
        "sqlalchemy.exc.OperationalError: table {table} has no column named {col}",
        "ERROR: syntax error at or near 'SELEC' in query on {table}",
        "ERROR 1049 (42000): Unknown database '{table}'",
        "MySQLdb._exceptions.OperationalError: (1045, \"Access denied for user\")",
        "ERROR 1264: Out of range value for column '{col}' at row {n}",
        "sqlite3.IntegrityError: UNIQUE constraint failed: {table}.{col}",
    ],
    "Git Error": [
        "fatal: not a git repository (or any of the parent directories): .git",
        "error: failed to push some refs to '{repo}'",
        "fatal: refusing to merge unrelated histories",
        "error: Your local changes to the following files would be overwritten by merge: {file}",
        "fatal: remote origin already exists.",
        "CONFLICT (content): Merge conflict in {file}",
        "fatal: The current branch {branch} has no upstream branch.",
        "error: pathspec '{branch}' did not match any file(s) known to git",
        "fatal: unable to access '{url}': Could not resolve host: github.com",
        "Permission denied (publickey).",
        "error: RPC failed; curl 56 GnuTLS recv error (-9)",
        "fatal: Authentication failed for '{url}'",
        "warning: LF will be replaced by CRLF in {file}",
        "error: cannot lock ref 'refs/heads/{branch}': is at {n} but expected {n2}",
        "fatal: unable to auto-detect email address",
        "error: Your branch is behind '{repo}' by {n} commits",
        "fatal: A branch named '{branch}' already exists.",
        "error: cannot pull with rebase: You have unstaged changes in {file}",
        "fatal: unable to access '{url}': SSL certificate problem",
    ],
    "Gradle Error": [
        "Execution failed for task ':app:{task}'.",
        "Could not resolve all files for configuration ':app:debugRuntimeClasspath'.",
        "Could not find method implementation() for arguments in build.gradle line {n}",
        "org.gradle.api.tasks.TaskExecutionException: Execution failed for task ':app:{task}'",
        "Duplicate class found in modules jetified-{lib} and jetified-{lib2}",
        "Manifest merger failed with multiple errors, see logs, task {task}",
        "Could not resolve {lib}.",
        "Minimum supported Gradle version is {ver}. Current version is {ver2}.",
        "SDK location not found. Define a valid SDK location with an ANDROID_HOME environment variable",
        "Unable to find method 'com.android.build.gradle.internal.dsl.BaseAppModuleExtension.{col}'",
        "com.android.builder.dexing.DexArchiveMergerException: Error while merging dex archives for task {task}",
        "Execution failed for task ':app:{task}'. AAPT2 error",
        "Could not determine the dependencies of task ':app:{task}'.",
        "Gradle build daemon disappeared unexpectedly during task {task}",
        "Could not find {lib}.",
        "Unable to resolve dependency for ':app@debug/compileClasspath': Could not resolve {lib}",
        "FAILURE: Build failed with an exception. Task ':app:{task}' failed with exit code {n}.",
        "org.gradle.api.GradleException: Could not create task ':app:{task}'.",
        "Plugin with id 'com.android.application' not found for task {task}",
        "Could not get unknown property 'flutter' for project ':app' during task {task}",
    ],
    "API Error": [
        "HTTP 401 Unauthorized: Invalid or missing authentication token calling {endpoint}",
        "HTTP 403 Forbidden: You do not have permission to access {endpoint}",
        "HTTP 404 Not Found: The requested endpoint {endpoint} does not exist",
        "HTTP 500 Internal Server Error at {endpoint}",
        "HTTP 429 Too Many Requests: Rate limit exceeded on {endpoint}",
        "ConnectionError: Failed to establish a new connection: [Errno 111] Connection refused to {endpoint}",
        "TimeoutError: Request to {endpoint} timed out after {n} seconds",
        "requests.exceptions.SSLError: certificate verify failed calling {endpoint}",
        "CORS policy: No 'Access-Control-Allow-Origin' header is present on {endpoint}",
        "JSONDecodeError: Expecting value: line 1 column 1 (char 0) from {endpoint}",
        "502 Bad Gateway from {endpoint}",
        "503 Service Unavailable: {endpoint} is temporarily down",
        "Invalid API key provided for {endpoint}",
        "HTTP 400 Bad Request: missing required field '{col}' calling {endpoint}",
        "requests.exceptions.ConnectTimeout: HTTPSConnectionPool for {endpoint}",
        "HTTP 422 Unprocessable Entity: validation failed for {endpoint}",
        "aiohttp.client_exceptions.ClientConnectorError: Cannot connect to host for {endpoint}",
        "GraphQL error: Cannot query field '{col}' on type 'Query' at {endpoint}",
    ],
}


def fill(template: str) -> str:
    return template.format(
        n=random.randint(1, 500),
        n2=random.randint(1, 500),
        file=random.choice(FILES + DART_FILES),
        pyfile=random.choice(FILES),
        dartfile=random.choice(DART_FILES),
        table=random.choice(TABLES),
        col=random.choice(COLUMNS),
        branch=random.choice(BRANCHES),
        repo=random.choice(REPOS),
        url=random.choice(URLS),
        endpoint=random.choice(ENDPOINTS),
        widget=random.choice(WIDGETS),
        module=random.choice(PY_MODULES),
        lib=random.choice(GRADLE_LIBS),
        lib2=random.choice(GRADLE_LIBS),
        task=random.choice(GRADLE_TASKS),
        ver=random.choice(GRADLE_VERSIONS),
        ver2=random.choice(GRADLE_VERSIONS),
    )


def build_dataset(examples_per_category: int = 90):
    rows = []
    for category, templates in TEMPLATES.items():
        seen = set()
        attempts = 0
        while len(seen) < examples_per_category and attempts < examples_per_category * 20:
            attempts += 1
            template = random.choice(templates)
            message = fill(template)
            if message not in seen:
                seen.add(message)
                rows.append((message, category))
    random.shuffle(rows)
    return rows


if __name__ == "__main__":
    rows = build_dataset()
    with open(OUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["message", "category"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT_PATH}")
