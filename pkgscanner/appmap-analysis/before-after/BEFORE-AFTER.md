# Before and after each fix, as AppMap recorded it

For every fix shown in the video: the recorded behavior before it (the finding), the code change, and the
recorded behavior after it, on the `appmap-fix` branch. The `.html` versions are the same
diagrams as standalone pages. Recordings are in `../evidence/` (before) and `../fix-evidence/` (after).

## 1. A report ID can reach other folders

**Before the fix:** A report ID can reach other folders ([page](1-report-id-before.html))

![Before the fix: A report ID can reach other folders](1-report-id-before.png)

**The fix:** Keep the report path in the reports folder

![The fix: Keep the report path in the reports folder](1-report-id-fix.png)

**After the fix:** The request is refused

![After the fix: The request is refused](1-report-id-after.png)

## 2. A report name can save files elsewhere

**Before the fix:** A report name can save files elsewhere ([page](2-report-name-before.html))

![Before the fix: A report name can save files elsewhere](2-report-name-before.png)

**The fix:** Allow only simple report names

![The fix: Allow only simple report names](2-report-name-fix.png)

**After the fix:** The name is checked first

![After the fix: The name is checked first](2-report-name-after.png)

## 3. A package name can pass an option to the scanner

**Before the fix:** A package name can pass an option to the scanner ([page](3-option-before.html))

![Before the fix: A package name can pass an option to the scanner](3-option-before.png)

**The fix:** Accept only package URLs

![The fix: Accept only package URLs](3-option-fix.png)

**After the fix:** The scanner never starts

![After the fix: The scanner never starts](3-option-after.png)

## 4. The access key is on the command line

**Before the fix:** The access key is on the command line ([page](4-token-argv-before.html))

![Before the fix: The access key is on the command line](4-token-argv-before.png)

**The fix:** Scan with a saved connection

![The fix: Scan with a saved connection](4-token-argv-fix.png)

**After the fix:** The key is off the command line

![After the fix: The key is off the command line](4-token-argv-after.png)

## 5. A timeout message includes the key

**Before the fix:** A timeout message includes the key ([page](5-token-timeout-before.html))

![Before the fix: A timeout message includes the key](5-token-timeout-before.png)

**The fix:** Report a timeout without the command line

![The fix: Report a timeout without the command line](5-token-timeout-fix.png)

**After the fix:** The message has no key

![After the fix: The message has no key](5-token-timeout-after.png)
