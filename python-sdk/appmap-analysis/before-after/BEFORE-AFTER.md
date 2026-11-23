# Before and after each fix, as AppMap recorded it

For every fix shown in the video: the recorded behavior before it (the finding), the code change, and the
recorded behavior after it, on the `appmap-fix` branch. The `.html` versions are the same
diagrams as standalone pages. Recordings are in `../evidence/` (before) and `../fix-evidence/` (after).

## 1. A failed page returns a shorter list

**Before the fix:** A failed page returns a shorter list

![Before the fix: A failed page returns a shorter list](1-failed-page-before.png)

**The fix:** Check every page for an error

![The fix: Check every page for an error](1-failed-page-fix.png)

**After the fix:** A failed page raises an error

![After the fix: A failed page raises an error](1-failed-page-after.png)

## 2. The token follows the next-page link

**Before the fix:** The token follows the next-page link

![Before the fix: The token follows the next-page link](2-token-before.png)

**The fix:** Follow next-page links on the same server only

![The fix: Follow next-page links on the same server only](2-token-fix.png)

**After the fix:** The token stays with the appliance

![After the fix: The token stays with the appliance](2-token-after.png)

## 3. Requests have no time limit

**Before the fix:** Requests have no time limit

![Before the fix: Requests have no time limit](3-timeout-before.png)

**The fix:** A time limit on every request

![The fix: A time limit on every request](3-timeout-fix.png)

**After the fix:** A silent appliance times out

![After the fix: A silent appliance times out](3-timeout-after.png)
