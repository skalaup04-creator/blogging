#!/usr/bin/env bash
set -euo pipefail
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
push_branch(){
  local auth
  auth=$(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)
  echo "::add-mask::$auth"
  git -c "http.https://github.com/.extraheader=AUTHORIZATION: basic $auth" push origin "HEAD:refs/heads/$1"
}
publish(){
  curl -fsS --max-time 25 -X POST -H "Authorization: Bearer $GH_TOKEN" \
    "$GITHUB_API_URL/repos/$GITHUB_REPOSITORY/pages/builds"
}
check_live(){
  for n in 1 2 3 4 5; do
    if env -u GH_TOKEN python3 monitor.py verify >> "$GITHUB_STEP_SUMMARY"; then return 0; fi
    sleep 30
  done
  return 1
}
same_head(){
  test "$(git ls-remote origin refs/heads/main | cut -f1)" = "$(git rev-parse HEAD)"
}
same_head
(
 cd reports
 git add README.md history.json
 if ! git diff --cached --quiet; then
   git commit -m 'Update public SEO observations'
   push_branch seo-reports
 fi
)
for file in site/*.html site/{robots.txt,sitemap.xml,feed.xml,llms.txt}; do
  name=$(basename "$file")
  [[ "$name" == google*.html ]] && continue
  [[ "$name" =~ ^[a-z0-9][-a-z0-9.]+$ && ! -L "$name" ]]
  cp "$file" "$name"
  git add -- "$name"
done
git add seo-focus.json
if git diff --cached --quiet; then
  if ! check_live; then same_head; publish; check_live; fi
  exit 0
fi
git commit -m 'Rebuild validated SEO pages from editorial sources'
push_branch main
if publish && check_live; then exit 0; fi
same_head
git revert --no-edit HEAD
push_branch main
echo 'Automatic deployment failed. Reverted the daily commit.' >> "$GITHUB_STEP_SUMMARY"
publish
for f in site/*.html site/{robots.txt,sitemap.xml,feed.xml,llms.txt}; do
  name=$(basename "$f")
  if [[ -f "$name" ]]; then cp "$name" "$f"; else rm "$f"; fi
done
check_live
exit 1
