import importlib.util

REQUIRED_PACKAGES = [
    "streamlit",
    "numpy",
    "pandas",
    "matplotlib",
    "fpdf",
    "pytest",
]

def verify_environment() -> None:
    missing = []
    for pkg in REQUIRED_PACKAGES:
        spec = importlib.util.find_spec(pkg)
        if spec is None:
            missing.append(pkg)
        else:
            module = __import__(pkg)
            version = getattr(module, "__version__", "version unavailable")
            print(f"[OK] {pkg}: {version}")

    if missing:
        print("\n[ERROR] Missing packages:", ", ".join(missing))
    else:
        print("\nEnvironment setup is complete and ready for Stage 2.")

if __name__ == "__main__":
    verify_environment()
