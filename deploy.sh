poetry version patch --next-phase && poetry build && poetry publish --build -r testpypi


# executar
python app/stk_rc/cli.py  --host-stk-ai http://localhost:3001 --host-token-stk-ai http://localhost:3001 --quick-command-id code-review-python-ptbr --client-id 123 --client-secret assa in_folder app

stk_rc  --host-stk-ai http://localhost:3001 --host-token-stk-ai http://localhost:3001 --quick-command-id code-review-python-ptbr --client-id 123 --client-secret assa in_folder app


pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ --upgrade stk_rc