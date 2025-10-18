import uvicorn
from fastapi import FastAPI
import os
import random
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from agents import Agent, Runner, function_tool, ModelSettings
from agents.extensions.models.litellm_model import LitellmModel
from tavily import TavilyClient
from urllib.parse import urlparse

app = FastAPI(title="OpenAI Agents Demo", version="1.0.0")

load_dotenv(override=True)


@function_tool
def get_weather(city: str) -> dict:
    print(f"\n   🔧 TOOL CALL: get_weather(city='{city}')")
    if city.lower() == "san francisco":
        temp = random.randint(60, 80)
    else:
        temp = random.randint(30, 40)

    result = {"city": city, "temperature": temp}
    print(f"   📡 TOOL RESPONSE: Temperature in {city} is {temp}°F")
    return result

class WeatherModel(BaseModel):
    city: str = Field(description="The city name")
    temperature: int = Field(description="Temperature in fahrenheit")
    recommendation: str = Field(description="What to wear or bring")

@app.get("/openai_weather_demo")
async def openai_weather_demo(city: str = "San Francisco"):
    print("\n" + "="*70)
    print("🌤️  OPENAI WEATHER AGENT DEMO")
    print("="*70)
    print(f"📍 Target City: {city}")
    print(f"🤖 Agent: openai_weather_agent (GPT-4o-mini)")
    print(f"🎯 Task: Check weather and provide clothing recommendations")
    print("-"*70)

    agent = Agent(
        name="openai_weather_agent",
        instructions=f"Use the get_weather tool to check the weather for {city} and provide helpful advice.",
        tools=[get_weather],
        model_settings=ModelSettings(model="gpt-4o-mini"),
        output_type=WeatherModel
    )

    human_input = f"What's the temperature in {city}? Give me advice on what to wear."
    print(f"\n💬 User Input: {human_input}")
    print("\n🔄 Agent Processing...")

    result = await Runner.run(agent, human_input)
    final_output = result.final_output_as(WeatherModel)

    print("\n✅ AGENT COMPLETED")
    print("-"*70)
    print(f"📊 Final Output:")
    print(f"   City: {final_output.city}")
    print(f"   Temperature: {final_output.temperature}°F")
    print(f"   Recommendation: {final_output.recommendation}")
    print("="*70 + "\n")

    return {"response": final_output}


@app.get("/mistral_weather_demo")
async def mistral_weather_demo(city: str = "San Francisco"):
    print("\n" + "="*70)
    print("🌟  MISTRAL WEATHER AGENT DEMO")
    print("="*70)
    print(f"📍 Target City: {city}")
    print(f"🤖 Agent: mistral_weather_agent (Mistral-Small-Latest)")
    print(f"🎯 Task: Check weather and provide clothing recommendations")
    print("-"*70)

    agent = Agent(
        name="mistral_weather_agent",
        instructions=f"Use the get_weather tool to check the weather for {city} and provide helpful advice.",
        tools=[get_weather],
        model=LitellmModel(model="mistral/mistral-small-latest", api_key=os.getenv("MISTRAL_API_KEY")),
        output_type=WeatherModel
    )

    human_input = f"What's the temperature in {city}? Give me advice on what to wear."
    print(f"\n💬 User Input: {human_input}")
    print("\n🔄 Agent Processing...")

    result = await Runner.run(agent, human_input)
    final_output = result.final_output_as(WeatherModel)

    print("\n✅ AGENT COMPLETED")
    print("-"*70)
    print(f"📊 Final Output:")
    print(f"   City: {final_output.city}")
    print(f"   Temperature: {final_output.temperature}°F")
    print(f"   Recommendation: {final_output.recommendation}")
    print("="*70 + "\n")

    return {"mistral_response": final_output}


def extract_domain(url: str) -> str:
    """Extract the domain from a URL"""
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except:
        return ""

@function_tool
def get_tavily_search(search_term: str = "Minnesota Vikings news"):
    """Initialize Tavily search tool"""
    tavily_client = TavilyClient()
    print(f"\n********* Search Term: {search_term} *********")
    response = tavily_client.search(search_term, num_results=5, time_range="day", topic="news")
    for t in response['results']:
        print(t['title'])
    return response


@app.get("/hello_llm_agents_evaluator")
async def hello_llm_agents_evaluator(sports_team: str, desired_positive_sentiment: bool = True):
    print("\n" + "="*70)
    print("🏆  MULTI-AGENT EVALUATOR DEMO")
    print("="*70)
    print(f"⚽ Sports Team: {sports_team}")
    print(f"🎭 Target Sentiment: {'Positive' if desired_positive_sentiment else 'Negative'}")
    print(f"🤖 Agents: FanAgent (searcher) + EvaluatorAgent (scorer)")
    print(f"🎯 Goal: Find news that scores {'≥8/10' if desired_positive_sentiment else '≤3/10'}")
    print("="*70 + "\n")

    # Track visited domains to avoid duplicates
    visited_domains = set()

    if desired_positive_sentiment:
        desired_result_sentiment = "positive"
    else:
        desired_result_sentiment = "negative"

    # Create a custom search function that filters out visited domains
    @function_tool
    def get_tavily_search_filtered(search_term: str = "Minnesota Vikings news"):
        """Search the web for news, filtering out previously visited domains"""
        tavily_client = TavilyClient()
        print(f"\n   🔧 TOOL CALL: get_tavily_search_filtered()")
        print(f"   🔍 Search Term: '{search_term}'")
        if visited_domains:
            print(f"   🚫 Excluding {len(visited_domains)} domain(s): {', '.join(list(visited_domains)[:3])}{'...' if len(visited_domains) > 3 else ''}")

        response = tavily_client.search(search_term, num_results=10, time_range="week", topic="news")

        # Filter out results from visited domains
        filtered_results = []
        print(f"   📰 Search Results:")
        for i, result in enumerate(response.get('results', []), 1):
            domain = extract_domain(result.get('url', ''))
            if domain and domain not in visited_domains:
                filtered_results.append(result)
                print(f"      ✓ [{i}] {result['title'][:60]}...")
            else:
                print(f"      ✗ [{i}] (filtered - duplicate domain)")

        # Limit to top 5 after filtering
        response['results'] = filtered_results[:5]
        print(f"   📡 TOOL RESPONSE: Returning {len(response['results'])} filtered articles\n")
        return response

    fan_instructions = f"""You are a passionate sports fan who searches the web for the latest news about your favorite team.
        Use the get_tavily_search_filtered tool to search for news about {sports_team}.

        IMPORTANT: The search results will contain:
        - Title: The article title
        - URL: The exact URL to the article (copy this EXACTLY as provided)
        - Content: A summary of the article

        Summarize the news you find in a few sentences and provide the EXACT URL from the search results.
        DO NOT modify or create URLs - use them exactly as they appear in the search results."""
    fan_initial_input = f"Search the web and look for some news about the {sports_team}. Summarize the news you find in a few sentences."

    evaluator_instructions = f"You evaluate whether the story about the sports team would appeal to fans looking for {desired_result_sentiment} news. You will be provided with a story and its source URL. Always use the EXACT URL provided - do not modify or create URLs."
    evaluator_base_prompt = f"Evaluate the story and score it from 1 to 10 on how much it would cheer up a fan having a bad day. When suggesting improvements, focus on finding more {desired_result_sentiment} stories."

    class FanOutput(BaseModel):
        story: str = Field(description="A short story summary about the sports team.")
        url: str = Field(description="A url to a relevant article about the sports team.")

    class EvaluatorOutput(BaseModel):
        score: int = Field(description="A score from 1 to 10 on how much the story would cheer up a fan having a bad day.")
        news_title: str = Field(description="Title of news story.")
        reasoning: str = Field(description="A short reasoning about why you gave the score.")
        suggested_improvements: str = Field(description=f"A short suggestion on how to improve your search terms to get your {desired_result_sentiment} desired results.")
        url: str = Field(description="A url to a relevant article about the sports team.")

        def is_amazingly_positive(self) -> bool:
            return self.score >= 8 
        
        def is_amazingly_negative(self) -> bool:
            return self.score <= 3
        
        def search_improvement_prompt(self) -> str:
            return f"Make sure to update search for {sports_team}. {self.suggested_improvements}"
        
        def meets_target(self, positive: bool) -> bool:
            """Check if score meets the target sentiment"""
            if positive:
                return self.is_amazingly_positive()
            else:
                return self.is_amazingly_negative()

    fan_agent = Agent(name="FanAgent", instructions=fan_instructions, tools=[get_tavily_search_filtered],
                      model_settings=ModelSettings(model="gpt-4o"), output_type=FanOutput)

    print("┌" + "─"*68 + "┐")
    print("│ 🤖 ATTEMPT #1: FanAgent Initial Search                            │")
    print("└" + "─"*68 + "┘")
    print(f"💬 Input: {fan_initial_input}")

    result = await Runner.run(fan_agent, fan_initial_input)
    fan_output = result.final_output_as(FanOutput)

    print(f"\n📝 FanAgent Output:")
    print(f"   Story: {fan_output.story[:100]}...")
    print(f"   URL: {fan_output.url}")

    # Track the domain from this result
    if fan_output.url:
        domain = extract_domain(fan_output.url)
        if domain:
            visited_domains.add(domain)
            print(f"   ➕ Added '{domain}' to exclusion list")

    print("\n┌" + "─"*68 + "┐")
    print("│ 🎯 EvaluatorAgent Scoring                                         │")
    print("└" + "─"*68 + "┘")

    evaluator_agent = Agent(name="EvaluatorAgent", instructions=evaluator_instructions,
                            model_settings=ModelSettings(model="gpt-4o"), output_type=EvaluatorOutput)
    evaluator_input = f"{evaluator_base_prompt}\n\nHere is the story: {fan_output.story}\n\nSource URL: {fan_output.url}"
    result = await Runner.run(evaluator_agent, evaluator_input)
    formatted_result = result.final_output_as(EvaluatorOutput)

    print(f"\n📊 Evaluation Result:")
    print(f"   Score: {formatted_result.score}/10")
    print(f"   Title: {formatted_result.news_title}")
    print(f"   Reasoning: {formatted_result.reasoning}")

    combine_attempts = [(fan_output, formatted_result)]

    attempt_count = 1
    max_attempts = 5

    while not formatted_result.meets_target(desired_positive_sentiment) and attempt_count < max_attempts:
        attempt_count += 1

        print(f"\n{'='*70}")
        print(f"⚠️  Score {formatted_result.score}/10 doesn't meet target. Retrying...")
        print(f"💡 Suggestion: {formatted_result.suggested_improvements}")
        print(f"{'='*70}\n")

        # Build fresh feedback prompt
        feedback_prompt = f"""Your previous search returned this story:
{fan_output.story}

This received a score of {formatted_result.score}/10.

Evaluator feedback: {formatted_result.reasoning}

Suggestions: {formatted_result.search_improvement_prompt()}

Please search again with improved search terms focusing on more {desired_result_sentiment} news about {sports_team}."""

        print("┌" + "─"*68 + "┐")
        print(f"│ 🤖 ATTEMPT #{attempt_count}: FanAgent Retry with Feedback" + " "*(68 - len(f"│ 🤖 ATTEMPT #{attempt_count}: FanAgent Retry with Feedback")) + "│")
        print("└" + "─"*68 + "┘")

        # Get new story
        result = await Runner.run(fan_agent, feedback_prompt)
        fan_output = result.final_output_as(FanOutput)

        print(f"\n📝 FanAgent Output:")
        print(f"   Story: {fan_output.story[:100]}...")
        print(f"   URL: {fan_output.url}")

        # Track the domain from this result
        if fan_output.url:
            domain = extract_domain(fan_output.url)
            if domain:
                visited_domains.add(domain)
                print(f"   ➕ Added '{domain}' to exclusion list")

        print("\n┌" + "─"*68 + "┐")
        print("│ 🎯 EvaluatorAgent Scoring                                         │")
        print("└" + "─"*68 + "┘")

        # Evaluate new story (fresh evaluation)
        evaluator_input = f"{evaluator_base_prompt}\n\nHere is the story: {fan_output.story}\n\nSource URL: {fan_output.url}"
        result = await Runner.run(evaluator_agent, evaluator_input)
        formatted_result = result.final_output_as(EvaluatorOutput)

        print(f"\n📊 Evaluation Result:")
        print(f"   Score: {formatted_result.score}/10")
        print(f"   Title: {formatted_result.news_title}")
        print(f"   Reasoning: {formatted_result.reasoning}")

        combine_attempts.append((fan_output, formatted_result))

    print(f"\n{'='*70}")
    if formatted_result.meets_target(desired_positive_sentiment):
        print(f"✅ SUCCESS! Score {formatted_result.score}/10 meets target after {attempt_count} attempt(s)")
    else:
        print(f"⏱️  Max attempts ({max_attempts}) reached. Final score: {formatted_result.score}/10")
    print(f"{'='*70}\n")

    return {"llm_response": combine_attempts}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)