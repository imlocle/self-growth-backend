#!/usr/bin/env bash
set -eu

cd "$(dirname "$0")"
test_python="${PYTHON:-${VIRTUAL_ENV:-.venv}/bin/python}"
test_command=("$test_python" -m pytest)
while [[ $# -gt 0 ]]; do
    case "$1" in
        -c|--coverage)
            test_command+=(--cov=src --cov-report=term-missing --cov-report=html)
            shift
            ;;
        -v|--verbose)
            test_command+=(-vv)
            shift
            ;;
        -m|--markers|-k|--keyword|-f|--file)
            if [[ $# -lt 2 ]]; then
                echo "Missing argument for $1" >&2
                exit 2
            fi
            case "$1" in
                -m|--markers) test_command+=(-m "$2") ;;
                -k|--keyword) test_command+=(-k "$2") ;;
                *) test_command+=("$2") ;;
            esac
            shift 2
            ;;
        -h|--help)
            echo "Usage: ./run_tests.sh [-c] [-v] [-m MARK] [-k EXPR] [-f PATH]"
            exit
            ;;
        *)
            echo "Unknown option: $1" >&2
            exit 2
            ;;
    esac
done

exec "${test_command[@]}"
