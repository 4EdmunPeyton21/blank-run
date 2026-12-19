# Lambda imports these modules by bare name (CodeUri: src/). This lets `import src.x` find the siblings too.
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
