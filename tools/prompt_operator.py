
from google.genai import types 

schema_prompt_operator = types.FunctionDeclaration(
    name="prompt_operator",
    description="Prompts the operator for things such as MFA. This tool should be used if asked to approve a push notification, like when you sign in to a website and it asks to verify in the app.",
)

prompt_operator_tool = types.Tool(
    function_declarations=[schema_prompt_operator]
)

# function to prompt operator for input(mfa)
def prompt_operator():
    print("Donny needs MFA Approced!")
    decision = ""
    while decision.lower() not in ("y", "n", "ye", "yes", "no"):
        decision = input("Do you wish to proceed? [Yes]/[No]\n")
    if decision.lower() in ("n", "no"):
        exit
    return types.FunctionResponse(
        name="prompt_operator",
        response={"result": "Operator has provided MFA."},
    )
