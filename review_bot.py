import os
import requests
from google import genai

# Configuration
GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
REPO = os.environ["GITHUB_REPOSITORY"]
PR_NUMBER = os.environ["PR_NUMBER"]

headers = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

def get_pr_diff():
    """Fetch the PR diff from GitHub API."""
    url = f"https://api.github.com/repos/{REPO}/pulls/{PR_NUMBER}"
    res = requests.get(url, headers=headers)
    pr_data = res.json()
    
    diff_url = pr_data["diff_url"]
    diff_res = requests.get(diff_url, headers=headers)
    return diff_res.text

def chunk_diff(diff, max_chars=4000):
    """Split large diffs into manageable chunks."""
    files = diff.split("diff --git")
    chunks = []
    current = ""
    
    for file_diff in files:
        if len(current) + len(file_diff) > max_chars:
            chunks.append(current)
            current = file_diff
        else:
            current += file_diff
    
    if current:
        chunks.append(current)
    
    return chunks

def review_code(diff_chunk):
    """Send code to Gemini for review."""
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""You are a senior software engineer conducting a code review. Analyze this pull request diff carefully.

Look for:
1. 🐛 Bugs — logic errors, off-by-one, null references
2. 🔒 Security issues — injection risks, exposed secrets, missing validation
3. ⚡ Performance problems — inefficient loops, unnecessary allocations
4. 📐 Edge cases — unhandled inputs, race conditions
5. ✅ Best practices — naming, structure, readability
#comment on each issue you find, providing line references and suggestions for improvement. If the code is clean, provide a positive summary.
Code diff:
{diff_chunk}

Provide a structured review with specific line references where possible."""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text

def post_comment(body):
    """Post review comment on the PR."""
    url = f"https://api.github.com/repos/{REPO}/issues/{PR_NUMBER}/comments"
    data = {"body": body}
    res = requests.post(url, headers=headers, json=data)
    return res.status_code == 201

def send_slack_notification(summary, pr_url):
    """Send Slack notification about the review."""
    slack_webhook = os.environ.get("SLACK_WEBHOOK_URL")
    if not slack_webhook:
        return
    
    message = {
        "text": f"🔍 *PR Review Complete*\n\n*Summary:* {summary}\n*PR Link:* {pr_url}"
    }
    requests.post(slack_webhook, json=message)

def main():
    print(f"🤖 Reviewing PR #{PR_NUMBER} in {REPO}")
    
    # Fetch diff
    print("📥 Fetching PR diff...")
    diff = get_pr_diff()
    print(f"📄 Diff size: {len(diff)} characters")
    
    # Chunk if needed
    chunks = chunk_diff(diff)
    print(f"📦 Split into {len(chunks)} chunks")
    
    # Review each chunk
    reviews = []
    for i, chunk in enumerate(chunks):
        print(f"🔍 Reviewing chunk {i+1}/{len(chunks)}...")
        review = review_code(chunk)
        reviews.append(review)
    
    # Combine reviews
    full_review = "\n\n".join(reviews)
    
    # Add header and verdict
    comment = f"""## 🤖 AI Code Review

**PR #{PR_NUMBER}**

{full_review}

---
*Automated review by Agentic PR Review Bot | Powered by Gemini 2.5 Flash*
"""
    
    # Post comment
    print("📝 Posting review comment...")
    if post_comment(comment):
        print("✅ Review posted successfully!")
    else:
        print("❌ Failed to post review")
    
    # Slack notification
    pr_url = f"https://github.com/{REPO}/pull/{PR_NUMBER}"
    send_slack_notification(f"PR #{PR_NUMBER} reviewed. {len(chunks)} files analyzed.", pr_url)

if __name__ == "__main__":
    main()