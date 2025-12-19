#!/bin/bash
# Test runner for jot project

echo "Running jot test suite..."
echo "========================="
echo

cd "$(dirname "$0")"

# Run all tests
python3 -m unittest discover -s tests -p 'test*.py' -v

# Capture exit code
EXIT_CODE=$?

echo
echo "========================="
if [ $EXIT_CODE -eq 0 ]; then
    echo "All tests passed!"
else
    echo "Some tests failed (exit code: $EXIT_CODE)"
fi

exit $EXIT_CODE
