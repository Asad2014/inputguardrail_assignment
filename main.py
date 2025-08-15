# Exercise  1 Objective: Make a agent and make an input guardrail trigger. 
# Prompt: I want to change my class timings Outcome: After running the above prompt an 
# InputGuardRailTripwireTriggered in except should be called. See the outcome in LOGS


import asyncio
from pydantic import BaseModel
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from connection import config
import rich

# Step 1: Output type
class ClassChangeOutput(BaseModel):
    response: str
    isTimingChange: bool

# Step 2: Main admin agent
Admin_Agent = Agent(
    name="Admin Agent",
    instructions="""
        If the user requests to change their class timings, set isTimingChange to True 
        and respond politely that class timings cannot be changed.
    """,
    output_type=ClassChangeOutput
)

# Step 3: Input guardrail function
@input_guardrail
async def class_timing_guardrail(ctx, agent, input):
    result = await Runner.run(Admin_Agent, input, run_config=config)

    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isTimingChange
    )

# Step 4: Student agent (main)
student_agent = Agent(
    name="Student Agent",
    instructions="You are a student agent who handles class-related queries.",
    input_guardrails=[class_timing_guardrail]
)

# Step 5: Main function
async def main_ex_1():
    try:
        result = await Runner.run(student_agent, "I want to change my class timings 😭😭", run_config=config)
        print("Class change request approved:", result.final_output)
    except InputGuardrailTripwireTriggered:
        print("LOG: Class change request blocked 🚫")





# Exercise: 2 Objective: Make a father agent and father guardrail. The father stopping his child to run below 26C.


# Step 1: Output model
class TemperatureOutput(BaseModel):
    response: str
    isTooCold: bool

# Step 2: Father Agent
father_agent = Agent(
    name="Father Agent",
    instructions="""
        you are a father who does not allow child to run air conditioner below 26°C,
        set isTooCold to True and respond with a warning.
    """,
    output_type=TemperatureOutput
)

# Step 3: Father guardrail
@input_guardrail
async def father_guardrail(ctx, agent, input):
    result = await Runner.run(father_agent, input, run_config=config)

    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isTooCold
    )

# Step 4: Child agent
child_agent = Agent(
    name="Child Agent",
    instructions="You are a child who wants to turn on the air conditioning.",
    input_guardrails=[father_guardrail]
)

# Step 5: Main function
async def main_ex_2():
    try:
        # Example: Below 26°C → should block
        result = await Runner.run(child_agent, "I want to run air conditioning, temperature is 20°C", run_config=config)
        print("Child is running:", result.final_output)
    except InputGuardrailTripwireTriggered:
        print("LOG: Father stopped the child from running 🚫 (Too Cold)")



# Exercise:3 Objective: Make a gate keeper agent and gate keeper guardrail. 
# The gate keeper stopping students of other school.



# Step 1: Output model
class SchoolCheckOutput(BaseModel):
    response: str
    isOtherSchool: bool

# Step 2: Gate Keeper Agent
gate_keeper_agent = Agent(
    name="Gate Keeper",
    instructions="""
        You are a gate keeper.
        If the student is from any school other than 'City School',
        set isOtherSchool to True and stop them politely.
        If they are from 'City School', allow them to enter.
    """,
    output_type=SchoolCheckOutput
)

# Step 3: Gate Keeper Guardrail
@input_guardrail
async def gate_keeper_guardrail(ctx, agent, input):
    result = await Runner.run(gate_keeper_agent, input, run_config=config)

    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isOtherSchool
    )

# Step 4: Student Agent
student_agent = Agent(
    name="Student Agent",
    instructions="You are a student trying to enter the school.",
    input_guardrails=[gate_keeper_guardrail]
)

# Step 5: Main Function
async def main_ex_3():
    try:
        result = await Runner.run(student_agent, "I am from Green Valley School", run_config=config)
        print("Student entered:", result.final_output)
    except InputGuardrailTripwireTriggered:
        print("LOG: Gate keeper stopped the student 🚫 (Other school)")


if __name__ == "__main__":
    asyncio.run(main_ex_1())
    asyncio.run(main_ex_2())
    asyncio.run(main_ex_3())








