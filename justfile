test:
    codecrafters test

submit: format
    codecrafters submit
    
format:
    ruff format && ruff check --select I --fix
