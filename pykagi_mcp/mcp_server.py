from __future__ import annotations
import asyncio
from typing import Annotated

from fastmcp import FastMCP
from pydantic import BaseModel
from pydantic import Field
from pykagi_ken import SUPPORTED_LANGUAGES
from pykagi_ken import search
from pykagi_ken import summarize

from pykagi_mcp.settings import settings

# Create MCP server instance
mcp = FastMCP('pykagi-mcp')


class SearchResponse(BaseModel):
    """Response model for search tool."""

    success: bool = Field(default=True, description='Whether the search was successful')
    content: str = Field(description='Formatted search results')
    error: str = Field(default='', description='Error message if search failed')


@mcp.tool(
    name='kagi_search_fetch',
    description=(
        'Fetch web results based on one or more queries using the Kagi.com web search engine. '
        "Use for general search and when the user explicitly tells you to 'fetch' results/information. "
        'Results from all queries given are numbered continuously, so that a user may be able to refer '
        'to a result by a specific number. Supports optional limit parameter to control results per query.'
    ),
)
async def kagi_search_fetch(
    queries: Annotated[
        list[str],
        Field(
            description=(
                'One or more concise, keyword-focused search queries. '
                'Include essential context within each query for standalone use.'
            ),
            min_length=1,
        ),
    ],
    limit: Annotated[
        int,
        Field(
            default=10,
            description='Maximum number of search results per query (default: 10, max: 50)',
            ge=1,
            le=50,
        ),
    ] = 10,
) -> SearchResponse:
    """
    Execute Kagi search for one or more queries.

    Args:
        queries: List of search queries
        limit: Maximum results per query

    Returns:
        SearchResponse with formatted results
    """
    try:
        if not queries:
            return SearchResponse(success=False, content='', error='Search called with no queries.')

        # Execute searches concurrently
        search_tasks = [search(query.strip(), settings.KAGI_SESSION_TOKEN, limit) for query in queries if query.strip()]

        # Wait for all searches with timeout
        results = await asyncio.gather(*search_tasks, return_exceptions=True)

        # Format results
        formatted_results = []
        errors = []
        result_number = 1

        for i, result in enumerate(results):
            if isinstance(result, Exception):
                errors.append(f'Query "{queries[i]}": {str(result)}')
                continue

            if not result or 'data' not in result:
                continue

            # Format search results
            for item in result['data']:
                if item.get('t') == 0:  # Search result
                    formatted_results.append(
                        f'{result_number}. {item.get("title", "No title")}\n'
                        f'   URL: {item.get("url", "")}\n'
                        f'   {item.get("snippet", "")}'
                    )
                    result_number += 1
                elif item.get('t') == 1:  # Related searches
                    related = item.get('list', [])
                    if related:
                        formatted_results.append(f'\nRelated searches: {", ".join(related)}')

        # Combine results
        content = '\n\n'.join(formatted_results)

        if errors:
            content += '\n\nErrors encountered:\n' + '\n'.join(errors)

        return SearchResponse(success=True, content=content or 'No results found.')

    except Exception as e:
        return SearchResponse(success=False, content='', error=f'Search error: {str(e)}')


class SummarizerResponse(BaseModel):
    """Response model for summarizer tool."""

    success: bool = Field(default=True, description='Whether the summarization was successful')
    content: str = Field(description='Summary text')
    error: str = Field(default='', description='Error message if summarization failed')


@mcp.tool(
    name='kagi_summarizer',
    description=(
        'Summarize content from a URL using the Kagi.com Summarizer API. '
        'The Summarizer can summarize any document type (text webpage, video, audio, etc.)'
    ),
)
async def kagi_summarizer(
    url: Annotated[
        str,
        Field(description='A URL to a document to summarize.'),
    ],
    summary_type: Annotated[
        str,
        Field(
            default='summary',
            description=(
                "Type of summary to produce. Options are 'summary' for paragraph prose "
                "and 'takeaway' for a bulleted list of key points."
            ),
        ),
    ] = 'summary',
    target_language: Annotated[
        str,
        Field(
            default='EN',
            description=(
                "Desired output language using language codes (e.g., 'EN' for English). "
                'If not specified, defaults to English.'
            ),
        ),
    ] = 'EN',
) -> SummarizerResponse:
    """
    Summarize content from a URL using Kagi Summarizer.

    Args:
        url: URL to summarize
        summary_type: Type of summary (summary or takeaway)
        target_language: Target language code

    Returns:
        SummarizerResponse with summary text
    """
    try:
        if not url:
            return SummarizerResponse(success=False, content='', error='Summarizer called with no URL.')

        # Validate summary type
        if summary_type not in ['summary', 'takeaway']:
            return SummarizerResponse(
                success=False,
                content='',
                error=f"Invalid summary_type: {summary_type}. Must be 'summary' or 'takeaway'.",
            )

        # Validate language
        if target_language and target_language not in SUPPORTED_LANGUAGES:
            # Warning but continue
            pass

        # Call summarize function
        result = await summarize(
            url=url,
            token=settings.KAGI_SESSION_TOKEN,
            summary_type=summary_type,
            target_language=target_language,
            is_url=True,
        )

        # Extract summary text
        if isinstance(result, dict) and 'data' in result and 'output' in result['data']:
            summary_text = result['data']['output']
        else:
            summary_text = str(result)

        return SummarizerResponse(success=True, content=summary_text)

    except Exception as e:
        return SummarizerResponse(success=False, content='', error=f'Summarization error: {str(e)}')
