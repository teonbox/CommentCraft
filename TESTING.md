# CommentCraft Testing Guide

This guide covers testing the CommentCraft application.

## Testing Prerequisites

Before testing, ensure:

1. Backend and frontend are running
2. AWS credentials are configured
3. AWS Bedrock access is enabled for Claude 3.5 Sonnet

## Manual Testing

### 1. Test Session Creation

**Test Case:** Create a new session for each platform

**Steps:**
1. Open http://localhost:8000 (or http://localhost:5173 for dev)
2. Click "Create New Session" button
3. Select platform: "大众点评"
4. Click "Create"
5. Verify: Redirected to session detail page

**Expected Result:**
- New session created
- Session title shows default format: "新评论 - 大众点评 - [timestamp]"
- Platform locked to selected option
- Empty conversation area
- Upload area visible (for first message)

**Repeat for:**
- "携程旅游"
- "京东淘宝"

---

### 2. Test Comment Generation (First Message)

**Test Case:** Generate comment with images

**Platform:** 大众点评 (Dianping - Restaurant)

**Steps:**
1. Create new session with platform "大众点评"
2. In text area, enter:
   ```
   今天去了一家川菜馆，点了麻婆豆腐、水煮鱼和夫妻肺片。麻婆豆腐特别好吃，麻辣鲜香。环境不错，适合朋友聚餐。人均80左右。
   ```
3. Upload 2-3 food images (if available)
4. Click "Generate Comment"
5. Wait for response (should be < 10 seconds)

**Expected Result:**
- Loading indicator appears
- Comment generated with:
  - Focus on food taste, atmosphere, service
  - Casual and warm tone
  - 100-300 characters length
  - Mentions specific dishes
- Title automatically generated (< 5 seconds)
- User message and AI response both appear in conversation
- Upload area disappears (for subsequent messages)
- Copy button available on AI response

---

### 3. Test Comment Refinement (Feedback Round)

**Test Case:** Refine generated comment with feedback

**Steps:**
1. After generating first comment (Test 2)
2. In text area, enter feedback:
   ```
   请加入更多关于服务质量的描述，还有店内装修风格
   ```
3. Click "Refine Comment"
4. Wait for response

**Expected Result:**
- New comment generated incorporating feedback
- Previous comment remains in conversation history
- No image upload available (text-only feedback)
- Both user feedback and new AI response added to conversation
- Can continue refining multiple times

---

### 4. Test Different Platforms

**Test Case A: 携程旅游 (Travel)**

**Input:**
```
去了杭州西湖，风景非常美。坐了游船，还去了雷峰塔。建议早上去，人少景美。门票40元，游船45元。地铁很方便，1号线直达。游玩大概需要4-5小时。
```

**Expected Output:**
- Detailed and guide-like tone
- 150-400 characters
- Includes transportation, duration, best time
- Practical tips for travelers

---

**Test Case B: 京东淘宝 (E-commerce)**

**Input:**
```
买了一个蓝牙耳机，音质很好，续航能力强。包装很精美，物流第二天就到了。客服态度很好，有问必答。这个价格很值。
```

**Expected Output:**
- Objective and detailed tone
- 50-200 characters
- Focus on product quality, logistics, value
- Mentions usage experience, seller service

---

### 5. Test Title Generation

**Test Case:** Manual title regeneration

**Steps:**
1. Open an existing session with conversation history
2. Click "Regenerate Title" button
3. Wait for response (< 5 seconds)

**Expected Result:**
- New title generated based on first user message
- Title updated in session header
- Title updated in session list (when returning to main page)
- Title is concise (max 20 characters)

---

### 6. Test Image Upload Validation

**Test Case A: Too Many Images**

**Steps:**
1. Create new session
2. Try to upload 21 images

**Expected Result:**
- Error message: "Maximum 20 images allowed"
- Upload rejected

---

**Test Case B: Invalid File Type**

**Steps:**
1. Create new session
2. Try to upload .txt or .pdf file

**Expected Result:**
- Error message about invalid file type
- Only JPG, JPEG, PNG, GIF, WebP allowed

---

**Test Case C: File Too Large**

**Steps:**
1. Create new session
2. Try to upload image > 5MB

**Expected Result:**
- Error message: "Image exceeds maximum size of 5MB"
- Upload rejected

---

**Test Case D: Images in Feedback Round**

**Steps:**
1. After first comment generation
2. Try to upload images with feedback

**Expected Result:**
- Error message: "Images can only be uploaded with the first message"
- Upload not allowed

---

### 7. Test Session Management

**Test Case A: Session List**

**Steps:**
1. Create 3-5 sessions
2. Go to main page
3. Verify session list

**Expected Result:**
- All sessions listed
- Ordered by last_modified (newest first)
- Each shows: title, platform tag, created date, modified date
- Click on session navigates to detail page

---

**Test Case B: Session Deletion**

**Steps:**
1. On main page, click delete button on a session
2. Confirm deletion dialog
3. Click "Delete"

**Expected Result:**
- Confirmation dialog appears
- After confirming: Session deleted
- Session removed from list
- Data directory for session removed

---

### 8. Test Copy Functionality

**Test Case:** Copy generated comment

**Steps:**
1. Generate a comment
2. Click "Copy" button on AI response
3. Paste into a text editor

**Expected Result:**
- Success message appears (1 second)
- Comment text copied to clipboard
- Can paste the full comment text

---

### 9. Test Error Handling

**Test Case A: Network Error**

**Steps:**
1. Stop backend server
2. Try to create session or generate comment

**Expected Result:**
- Error message displayed
- Retry button available (if applicable)
- Application doesn't crash

---

**Test Case B: AWS Credentials Issue**

**Steps:**
1. Remove/invalidate AWS credentials
2. Try to generate comment

**Expected Result:**
- Error message about AWS/Bedrock access
- User-friendly error message
- Retry button available

---

### 10. Test Responsive Design

**Test Case A: Mobile View**

**Steps:**
1. Open application on mobile device or resize browser to mobile width
2. Test all features

**Expected Result:**
- Layout adapts to mobile screen
- Buttons are touch-friendly
- Image upload works via camera/gallery
- Conversation area scrollable
- All features accessible

---

**Test Case B: Desktop View**

**Steps:**
1. Open on desktop browser
2. Test drag-and-drop image upload

**Expected Result:**
- Can drag images from file explorer
- Can drop onto upload area
- Images preview correctly

---

### 11. Test Usage Guide

**Test Case:** Navigate and read guide

**Steps:**
1. Click "Usage Guide" button
2. Explore guide content
3. Click "Back to Sessions"

**Expected Result:**
- Guide page loads with complete information
- Platform-specific examples visible
- Collapsible sections work
- Tips and workflow clearly displayed
- Back button returns to session list

---

### 12. Test Conversation History

**Test Case:** Multiple rounds of refinement

**Steps:**
1. Generate initial comment
2. Provide feedback 3-4 times
3. Verify conversation history

**Expected Result:**
- All messages preserved in order
- User and assistant messages alternate
- Images shown with first user message
- Each message has timestamp
- Conversation scrollable
- Old messages remain visible

---

## Performance Testing

### Test Case: Comment Generation Speed

**Expected:** < 10 seconds

**Steps:**
1. Generate 10 comments (different sessions)
2. Measure time for each
3. Calculate average

**Pass Criteria:** Average < 10 seconds

---

### Test Case: Title Generation Speed

**Expected:** < 5 seconds

**Steps:**
1. Generate/regenerate 10 titles
2. Measure time for each
3. Calculate average

**Pass Criteria:** Average < 5 seconds

---

### Test Case: Concurrent Sessions

**Expected:** Support at least 10 concurrent sessions

**Steps:**
1. Create 10+ sessions
2. Generate comments in multiple sessions simultaneously
3. Monitor application performance

**Pass Criteria:**
- All requests complete successfully
- No significant slowdown
- No errors

---

## Automated Testing (Future)

### Unit Tests

Create `backend/tests/test_strategies.py`:

```python
import pytest
from strategies.comment_strategy import get_strategy

def test_dianping_strategy():
    strategy = get_strategy("大众点评")
    assert strategy.get_platform_name() == "大众点评"
    prompt = strategy.get_comment_prompt("好吃", [])
    assert "100-300" in prompt

def test_ctrip_strategy():
    strategy = get_strategy("携程旅游")
    assert strategy.get_platform_name() == "携程旅游"
    prompt = strategy.get_comment_prompt("风景好", [])
    assert "150-400" in prompt

def test_jd_strategy():
    strategy = get_strategy("京东淘宝")
    assert strategy.get_platform_name() == "京东淘宝"
    prompt = strategy.get_comment_prompt("质量好", [])
    assert "50-200" in prompt

def test_invalid_platform():
    with pytest.raises(ValueError):
        get_strategy("invalid_platform")
```

Run: `pytest backend/tests/`

---

### Integration Tests

Create `backend/tests/test_api.py`:

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_session():
    response = client.post("/api/sessions/create", 
                           json={"platform": "大众点评"})
    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "大众点评"
    assert "session_id" in data

def test_list_sessions():
    response = client.get("/api/sessions/list")
    assert response.status_code == 200
    data = response.json()
    assert "sessions" in data

def test_invalid_platform():
    response = client.post("/api/sessions/create",
                           json={"platform": "invalid"})
    assert response.status_code == 400
```

---

### Frontend Tests (Vitest)

Create `frontend/src/tests/SessionList.spec.js`:

```javascript
import { mount } from '@vue/test-utils'
import SessionList from '@/views/SessionList.vue'

describe('SessionList', () => {
  it('renders session list', () => {
    const wrapper = mount(SessionList)
    expect(wrapper.find('.session-list').exists()).toBe(true)
  })

  it('shows create button', () => {
    const wrapper = mount(SessionList)
    expect(wrapper.find('button').text()).toContain('Create New Session')
  })
})
```

---

## Testing Checklist

Before deploying to production:

- [ ] All manual test cases pass
- [ ] Comment generation < 10 seconds
- [ ] Title generation < 5 seconds
- [ ] Image upload validation works
- [ ] Session management (CRUD) works
- [ ] Error handling works correctly
- [ ] Mobile responsive design works
- [ ] Desktop drag-and-drop works
- [ ] Copy to clipboard works
- [ ] Multiple refinement rounds work
- [ ] Platform-specific comment styles verified
- [ ] AWS Bedrock integration works
- [ ] Session persistence works
- [ ] Image storage works
- [ ] Conversation history preserves correctly

---

## Troubleshooting Test Failures

### Issue: Comment Generation Timeout

**Possible Causes:**
1. AWS Bedrock throttling
2. Large images taking too long to process
3. Network latency

**Solutions:**
- Check AWS Bedrock quotas
- Reduce image sizes
- Increase timeout values

---

### Issue: Images Not Loading

**Possible Causes:**
1. Incorrect file paths
2. Missing data directory
3. File permissions

**Solutions:**
- Check data/ directory exists
- Verify file permissions (755 for dirs, 644 for files)
- Check console for path errors

---

### Issue: Session Not Found

**Possible Causes:**
1. Session deleted
2. Data directory moved/deleted
3. Session ID mismatch

**Solutions:**
- Verify session exists in data/ directory
- Check for manual file deletions
- Verify session ID in URL

---

## Test Data

### Sample Restaurant Review (大众点评)

```
今天和朋友去了这家新开的川菜馆。点了招牌麻婆豆腐、水煮鱼、宫保鸡丁和夫妻肺片。麻婆豆腐是真的绝，麻辣鲜香，豆腐嫩滑，下饭神器！水煮鱼也很不错，鱼片很新鲜，汤底够麻够辣。

环境挺好的，装修有川渝特色，很有氛围。服务员态度热情，上菜速度也快。就是周末人比较多，建议提前订位。

人均消费大概80-100元，性价比很高。推荐给喜欢吃辣的朋友！
```

### Sample Travel Review (携程旅游)

```
这次杭州三日游，西湖是必去的景点。

交通：地铁1号线龙翔桥站下车，步行5分钟到西湖。很方便。

游玩路线：建议早上8点前到，人少景美。我们走的是断桥残雪→白堤→平湖秋月→曲院风荷路线。全程步行大约3-4小时。

亮点：坐了西湖游船（45元/人），可以从水上欣赏风景，很值得。雷峰塔门票40元，登塔可以俯瞰整个西湖，视野极佳。

建议：穿舒适的鞋子，带好防晒用品。春秋季节最适合游览。周末人多，工作日去更舒适。
```

### Sample Product Review (京东淘宝)

```
买的这款蓝牙耳机，用了一周感觉很不错。

外观：黑色磨砂质感，看起来很有档次。充电盒小巧便携，放口袋刚好。

音质：低音浑厚，高音清澈，适合听流行音乐。降噪效果不错，地铁上也能听清楚。

续航：充一次电可以用6-7小时，充电盒可以充3次左右。基本满足一周使用。

物流：下单第二天就收到了，包装很仔细，没有损坏。

客服：有问题咨询客服，回复很快，态度也好。

总体来说，这个价位的耳机性价比很高，推荐购买！
```

---

## Reporting Issues

When reporting test failures, include:

1. Test case name
2. Steps to reproduce
3. Expected vs actual result
4. Screenshots/error messages
5. Browser/device information
6. Backend logs
7. Network tab (if relevant)

Format:
```
**Test Case:** [Name]
**Platform:** [Browser/Device]
**Steps:**
1. Step 1
2. Step 2

**Expected:** [Description]
**Actual:** [Description]

**Logs:**
[Paste relevant logs]

**Screenshots:**
[Attach screenshots]
```
