File sharing from the command line: curl a file up and get a link back, or drop it on the web page. Links can stop working after a set number of downloads or days, and every upload gets its own deletion link.

Open `http://<your-host>:8075` and drop some files on the page. Your browser asks for the upload username and password the first time, then shows each file's link and a deletion token.

From a terminal it's `curl -u transfer:<password> --upload-file ./hello.txt http://<your-host>:8075/hello.txt`, which prints the link (add `-i` to see the deletion link too).

Links are built from the address you're on, and anyone with one can download without logging in. Add `-H "Max-Downloads: 1"` or `-H "Max-Days: 5"` to the curl for a link that stops working. Files stay until you delete them unless you set the days field, and an expired link's file only goes once that clean-up runs.

Everything lives in the `transfer-sh-data` folder, so it survives updates. To change the password, edit it in its settings and redeploy. The page loads GitHub's star buttons and repo stats, nothing else.

Docs: https://github.com/dutchcoders/transfer.sh#readme
