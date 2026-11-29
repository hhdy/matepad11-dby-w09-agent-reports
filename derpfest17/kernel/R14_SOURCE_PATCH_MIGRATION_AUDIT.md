# R14 source and patch migration audit

- Date UTC: 2026-11-29T09:01:20Z
- Workflow run: 46245109746
- Task branch commit: ab94605b3582675c576c5a4cde70713e34b5cd1b
- R14 tag: android17-6.18-2026-09_r14
- R14 expected commit: 26c72498ee16574e937fb78bbdd2c4ddf3e806
- R14 build ID: 16943748
- Previous ACK 6.18.33 tag: android17-6.18.33_r00
- Previous ACK 6.18.33 commit: 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Prior patch input commit: aafae6b55b001f7e992514e457070c550bb58a45

## Stage state
- Manifest fetch: success
- Manifest sync: skipped
- Trusted mirror fallback: failure
- Source comparison: skipped
- Patch application: skipped

Artifact endpoint response probe:
/home/runner/work/_temp/r14-artifacts/r14-artifact-index.bin: HTML document, ASCII text
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Artifacts</title>
  <link rel="icon" href="/public_builds/static/favicon.ico">
  <script src="/public_builds/js/webcomponents/webcomponentsjs/webcomponents-lite.min.js"></script>
    
      
        <script rel="import" href="/public_builds/elements/artifact_page/artifact_page_bin_out/artifact_page_bin.js?c=481870653549667014"></script>
      
    
  <style>
    body {
      margin: 0;
    }
  </style>
</head>
<body class="fullbleed">
  <dom-bind id="app">
    <template>
      
<artifact-page-state id="state" store="{{ store }}"></artifact-page-state>
<artifact-page-app state="[[state]]" store="[[store]]" id="artifact_page"></artifact-page-app>
    </template>
  </dom-bind>
  <script>
    (function() {
      'use strict';
      function onChange() {
        window.removeEventListener('load', onChange);
        window.removeEventListener('dom-change', onChange);
        window.removeEventListener('HTMLImportsLoaded', onChange);
        var data = {"CacheBust":"481870653549667014","Debug":false,"JsImport":true,"PageElement":"artifact-page","PageID":"artifact_page","Public":true,"RootDir":"artifact_page"};
		var elementsScript = document.createElement('script');
		var baseUrl = data['Public'] ? "/public_builds" : "/builds";
    if (data['Debug']) {
        elementsScript.src = baseUrl + "/dev/" + data['PageID'] + ".js";
    } else {
        elementsScript.src = baseUrl + "/elements/" + data['RootDir'] + "/" + data['PageID'] + "_bin_mashed.js?c=" + data['CacheBust'];
    }
		document.body.appendChild(elementsScript);
        
  var JSVariables = {"archived":false,"attemptId":"latest","authed":false,"branchName":"aosp_kernel-common-android17-6.18-2026-09","buildId":"16943748","forceLogin":false,"idToken":null,"releaseCandidateName":"","targetName":"kernel_aarch64"};
  new Promise(function(res) { window.addEventListener('state-ready', function(){ return res()})}).then(function() {
    const stateProvider = document.querySelector('#state');
    app.state = stateProvider;
    var releaseName = JSVariables['releaseCandidateName'];
    releaseName = releaseName === 'None' ? '' : releaseName;
    const store = {};
    store.targetName = JSVariables['targetName'];
    store.buildId = JSVariables['buildId'];
    store.branchName = JSVariables['branchName'];
    store.attemptId = JSVariables['attemptId'];
    store.releaseCandidateName = releaseName;
    store.archived = JSVariables['archived'];
    store.idToken = JSVariables['idToken'];
    store.authed = JSVariables['authed'];
    store.forceLogin = JSVariables['forceLogin'];
    app.store = store;
    }
  );
      }
      window.addEventListener('load', onChange);
      window.addEventListener('dom-change', onChange);
      window.addEventListener('HTMLImportsLoaded', onChange);
    })();
  </script>
  <script type="text/javascript" src="//www.gstatic.com/feedback/api.js" async></script>
  <script>
    (function() {
      var data = {"ProductId":"5093044","ProductVersion":"481870653549667014"};
    function showFeedback() {
      userfeedback.api.startFeedback({
        'productId': data['ProductId'],
        'productVersion': data['ProductVersion']
      });
    };
    window.__showFeedback = showFeedback;
    })();
  </script>
    <script async src="https://www.googletagmanager.com/gtag/js?id=UA-54095413-10"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){dataLayer.push(arguments);}
      gtag('js', new Date());
      gtag('config', 'UA-54095413-10');
    </script>
</body>
</html>
MANIFEST_FETCH=BLOCKED
TRY https://ci.android.com/builds/submitted/16943748/manifest_16943748.xml
TRY https://ci.android.com/builds/submitted/16943748/kernel_aarch64/latest/manifest_16943748.xml
TRY https://ci.android.com/builds/submitted/16943748/kernel_aarch64/latest/manifest.xml
TRY_ARTIFACT_DOWNLOAD=https://android-build.googleplex.com/builds/submitted/16943748/kernel_aarch64/latest/manifest_16943748.xml
R14_HEAD=26c72498ee16574e937fb78bfbbdd2c4ddf3e806
R14_TREE=d50844ca0c3ef306d8569b6524df2f8fde7607ce
R14_TAG_OBJECT=4ddd8e8c3e672665c51b034b713211c287dcdbaf
R14_PEELED_COMMIT=26c72498ee16574e937fb78bfbbdd2c4ddf3e806
SOURCE_REMOTE=linaro

## Boundary
This workflow only fetches public source, compares immutable commits and applies patches in a disposable GitHub-hosted worktree. It does not build, package, boot, access a device or write partitions.
No patch is copied into the R14 source branch by this workflow.
