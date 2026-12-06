Output assets/demo.gif

Set Shell "bash"
Set FontSize 14
Set Width 1000
Set Height 580
Set Padding 20
Set WindowBar Colorful
Set Theme "Catppuccin Mocha"
Set TypingSpeed 25ms
Set Framerate 10

Hide
Type "export PS1='$ '"
Enter
Type 'export PATH="$PWD/.venv/bin:$PATH"'
Enter
Type "python assets/mock_api.py 18765 & MOCK_PID=$!"
Enter
Type 'export RX_RESUME_URL="http://127.0.0.1:18765" RX_RESUME_API_KEY="rx_demo_v6_key"'
Enter
Type "sleep 0.5 && clear"
Enter
Sleep 500ms
Show

Type "# 1. Check Reactive Resume v6.1.1 server health"
Enter
Sleep 300ms
Type "rxresume health"
Enter
Sleep 1800ms

Type "# 2. List, inspect, and export resumes"
Enter
Sleep 300ms
Type "rxresume resumes list"
Enter
Sleep 1800ms
Type "rxresume resumes get res_01j8k9m2"
Enter
Sleep 1800ms
Type "rxresume resumes download res_01j8k9m2 --format pdf -o /tmp/backend-cv.pdf"
Enter
Sleep 1500ms

Type "# 3. Standalone cover letters & document counts"
Enter
Sleep 300ms
Type "rxresume cover-letters list"
Enter
Sleep 1600ms
Type "rxresume documents counts"
Enter
Sleep 1600ms

Type "# 4. Track job applications"
Enter
Sleep 300ms
Type "rxresume applications list"
Enter
Sleep 1800ms

Type "# 5. Offline Python SDK (MockRxResumeClient)"
Enter
Sleep 300ms
Type `python -c "from reactive_resume.testing import MockRxResumeClient; from reactive_resume.models import ResumeImportData; from reactive_resume.utils.json_resume import validate_json_resume; c = MockRxResumeClient(); r = c.resumes.create(ResumeImportData(title='Staff CV')); ok, _ = validate_json_resume(c.resumes.export_json_resume(r.id)); print(f'Created {r.id} | PDF: {len(c.resumes.export(r.id))}B | JSON Resume valid: {ok}')"`
Enter
Sleep 2500ms

Hide
Type "kill $MOCK_PID 2>/dev/null; rm -f /tmp/backend-cv.pdf"
Enter
