# Stackspot Ai Remote Command

This CLI tool is designed to interact with StackSpot AI for code review and analysis. It allows you to review code changes in Git repositories or entire directories, leveraging the power of StackSpot AI's remote quick commands.

## Table of Contents

- [Features](#features)
- [Installation](#installation)
  - [Prerequisites](#prerequisites)
  - [Install via pip](#install-via-pip)
- [Usage](#usage)
  - [Global Options](#global-options)
  - [Commands](#commands)
    - [Review File (file-review)](#command-file-review)
    - [Review Changes (diff-review)](#command-diff-review)
    - [Review Folder (folder-review)](#command-folder-review)
  - [Examples](#examples)
  - [Configuration](#configuration)
- [License](#license)

## Features

- Review code changes between Git branches.
- Review all files in a specified directory.
- Generate detailed code review reports.
- Support for ignoring specific files and directories.
- Proxy configuration and retry mechanisms for API requests.
- Authentication via StackSpot AI API.

## Installation

### Prerequisites

- Python 3.11+
- StackSpot AI Account
- StackSpot AI Quick Command ID

### Install via pip

You can install the CLI directly from PyPI using `pip`:

```bash
pip install stk_rc
```

### Usage
You can use the CLI tool by running the cli.py script. The general command structure is:
```bash
stk_rc [OPTIONS] COMMAND [ARGS]app.stk_rc..
```

### Global Options
Command Options The CLI provides several options that can be passed globally or for specific commands:

- `--quick-command-id <string>`: **Remote Quick Command ID**: The unique identifier for the remote quick command on the STK AI portal (required).
- `--client-id <string>`: **Client ID**: The client identifier generated on the StackSpot AI platform (required).
- `--client-secret <string>`: **Client Secret**: The client secret generated on the StackSpot AI platform (required).
- `--realm <string>`: **Realm**: The domain where the authentication token will be generated (default: "zup").
- `--retry-timeout <int>`: **Retry Timeout**: The wait time (in seconds) between response checks (default: 10 seconds).
- `--retry-max-attempts <int>`: **Max Retry Attempts**: The maximum number of retries to wait for the callback (default: 10).
- `--host-stk-ai <string>`: **STK AI API Host**: The host URL for the STK AI API (default: https://genai-code-buddy-api.stackspot.com).
- `--host-token-stk-ai <string>`: **Token API Host**: The host URL for the token API (default: https://idm.stackspot.com).
- `--https-proxy <string>`: **HTTPS Proxy**: The HTTPS proxy to be used for requests.
- `--http-proxy <string>`: **HTTP Proxy**: The HTTP proxy to be used for requests.
- `--report-filename <string>`: **Report Filename**: The name of the report file to be generated (default: "report.txt").
- `--report-directory <string>`: **Report Directory**: The directory where the report will be saved (default: "reports").
- `--ignored-directories <string>`: **Ignored Directories**: A comma-separated list of directories to be ignored during the review process.
- `--ignored-files <string>`: **Ignored Files**: A comma-separated list of files to be ignored during the review process.
- `--extension <string>`: **File Extension**: The file extension to be reviewed (default: ".py").
- `--directory <string>`: **Directory Path**: The path to the directory where the files to be reviewed are located (default: ".").
- `--debug/--no-debug`: **Debug Mode**: Enable or disable debug mode for detailed logging.

## Commands

### Command: file-review
This command send a file to be reviewd by AI

#### Example:
```bash
stk_rc file-review file_name.py
```

### Command: folder-review
This command reviews all files in a specified directory.

#### Example:

```bash
stk_rc folder-review --directory ./src
```

#### Examples
Reviewing all files in the current directory:
```bash
stk_rc folder-review
```

Comparing changes between branches and generating a report:
```bash
stk_rc diff-review --base-branch main --compare-branch feature-branch --report-filename diff_report.txt
```

Ignoring specific directories and files during review:
```bash
stk_rc folder-review --ignored-directories .git --ignored-files config.py
```

### Command: diff-review
This command reviews changes between two branches in a Git repository. It compares the specified branches and analyzes the modified files.

#### Options:
  --base-branch <string>: The branch that should be the base for comparison (default: "main").
  --compare-branch <string>: The branch to compare against the base (default: "develop").

#### Example:
```bash
stk_rc diff-review --base-branch main --compare-branch feature-branch
```

### Configuration
You can configure environment variables to set default values for the options:

HTTPS_PROXY, HTTP_PROXY: Proxies for requests.
STK_RC_RETRY_TIMEOUT, STK_RC_MAX_ATTEMPTS: Retry settings.
STK_RC_REALM, STK_RC_HOST, STK_RC_HOST_TOKEN: API configuration.
STK_RC_CLIENT_ID, STK_RC_CLIENT_SECRET, STK_RC_ID_QUICK_COMMAND: Authentication credentials.


### License
This project is licensed under the MIT License. See the LICENSE file for details.