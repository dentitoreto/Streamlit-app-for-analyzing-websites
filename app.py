import streamlit as st
import os
import json
from firecrawl import FirecrawlApp
import openai
from dotenv import load_dotenv

# Configurations
st.set_page_config(
    page_title='AI Content Analysis Dashboard',
    page_icon='🪲',
    layout='wide'
)

# API KEY Setup
try:
    firecrawl_api_key = os.environ["FIRECRAWL_API_KEY"]
    openai_api_key = os.environ["OPENAI_API_KEY"]
except KeyError:
    st.error("API keys not found! Please create .env file and set your keys")    
    st.stop()
    
    
# Core functions
def scrape_content(url):
    """Uses Firecrawl to scrape the main content from a URL"""
    if not url:
        return None
    try:
        app = FirecrawlApp(api_key=firecrawl_api_key)
        scraped_data = app.scrape(url, formats=["markdown"])
        return scraped_data.markdown
    
    except Exception as e:
        st.error(f"Failed to scrape the URL: {e}")
        return None
    
def analyze_content_with_llm(content):
    """Uses a LLM to summarize, categorize, and analyze sentiment"""
    if not content:
        return None
    try:
        system_prompt = """
            You are an expert content analyst. Analyze the provided text and return a JSON object with following keys 
            1.'summary': A concise, one-paragraph summary.
            2.'category': The most relevant category (e.g., 'Technology', 'Finance', 'Health')
            3.'sentiment': The overal sentiment ('Positive', 'Negative', 'Neutral')
        """
        response = openai.chat.completions.create(
            model = "gpt-4o",
            response_format = {"type" : "json_object"},
            messages = [
                {"role" : "system", "content" : system_prompt},
                {"role" : "user", "content" : content}
            ]
        )
        return json.load(response.choices[0].message.content)
        
    except Exception as e:
        st.error(f"Failed to analyze content by LLM: {e}")
        return None
    
# Streamlit UI
st.title("AI On-Demand Website Analyzer")
st.mardown("Enter a URL to scrape its content and get an AI-powered summary, category and sentiment analysis")

url_input = st.text_input("Enter URL to analyze:", placeholder="https://example.com/article")

if st.button("Analyze URL", type="primary"):
    if url_input:
        with st.spinner('Scrapping the website with Firecrawl...'):
            scraped_markdown = scrape_content(url=url_input)
            
        if scraped_markdown:
            st.success("Scraping successful!")
            
            with st.spinner('AI is analyzing the content...'):
                analysis_result = analyze_content_with_llm(content=scraped_markdown)
                
            if analysis_result:
                st.success("Analysis complete!")
                st.subheader("Analysis Results")
                
                col1, col2 = st.columns(2)
                col1.info(f"**Category**: {analysis_result.get('category', 'N/A')}")
                col2.info(f"**Sentiment**: {analysis_result.get('sentiment', 'N/A')}")
                
                st.subheader("Summary")
                st.write(analysis_result.get('summary', 'Could not generate summary'))
                with st.expander("View Raw Scraped Content (Markdown)"):
                    st.markdown(scraped_markdown)
    else:
        st.warning("Please enter a URL to analyze")


# Run the Streamlit UI app
# in terminal execute: streamlit run app.py



                