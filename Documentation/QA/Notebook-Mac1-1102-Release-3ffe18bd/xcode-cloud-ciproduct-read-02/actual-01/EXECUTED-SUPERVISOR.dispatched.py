"""New single-endpoint ASC binding of the existing direct finite Mac1 caller."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,base64,signal,shutil,stat,socket,importlib.util,re,resource
sys.dont_write_bytecode=True
PLAN=json.loads("{\"schema\":\"NotebookASCCiProductRead.v1\",\"state\":\"SOURCE_ONLY_NOT_ADMITTED\",\"phase\":\"asc-xcode-cloud-ciproduct-read-01\",\"owner\":\"/root/apple_notes_sync\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"runRoot\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/asc-xcode-cloud-ciproduct-read-02\",\"endpoint\":\"https://api.appstoreconnect.apple.com/v1/apps/6840483652/ciProduct\",\"appID\":\"6840483652\",\"method\":\"GET\",\"getAttemptsMax\":1,\"followRelationshipURLs\":false,\"redirectsAllowed\":false,\"mutationMethods\":[],\"credentialTransport\":\"Existing installed env.sh and exact original ES256 token construction; no credential output/persistence or auth/keychain/configuration change\",\"environmentLoader\":\"/Users/m1/.config/apple-signing/env.sh\",\"originalObserverPath\":\"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/source/Tools/Release/Notebook/observe_release_build.py\",\"originalObserverSHA256\":\"9a5edd81a651a162706907213a4eab41a48af3b7a7e7cb55550426ddb3bc6a92\",\"identityModulePath\":\"/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py\",\"identityModuleSHA256\":\"cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059\",\"callerContract\":{\"prefix\":[\"/bin/launchctl\",\"asuser\",\"501\",\"/usr/bin/sudo\",\"-n\",\"-H\",\"-u\",\"m1\"],\"userUID\":501,\"userGID\":20,\"environmentLoader\":\"/Users/m1/.config/apple-signing/env.sh\",\"pythonPath\":\"/usr/bin/python3\",\"keychainUnlock\":false,\"authRefresh\":false,\"NotesCallerPermissionPortabilityClaim\":false},\"wholeSeconds\":60,\"activeSeconds\":40,\"closureReserveSeconds\":20,\"requestTimeoutMaximumSeconds\":30,\"ownRAMBytes\":268435456,\"ownNEWBytes\":16777216,\"osDiskBytes\":4294967296,\"osRAMBytes\":2684354560,\"ordinaryMinimumDiskBytes\":536870912,\"ordinaryMinimumRAMBytes\":536870912,\"responseCapBytes\":131072,\"responseCapProvenance\":\"Explicit local first-GET envelope; Apple docs specify no numerical response-byte cap\",\"metadataCapBytes\":1048576,\"metadataPSCapBytes\":1048576,\"controls\":{\"asc_ci_product_read.py\":\"f48fa22773ded5ef651d2e43582eec69a61d1cfd3e1f6c7e588f8ba42c9126e9\",\"ASC-PHYSICAL.template.py\":\"8989463259e145561e69eab3d81faf936410462ece77b9e0ab7855d7bfd87a44\"},\"supervisorSHA256\":\"511fc211d84abc480454c25e30da9fb260dcd2da5cca2cef08b0970e70b0c480\",\"runtimeAuthority\":null,\"runtimeAdmission\":false,\"actualHTTPStatus\":null,\"actualProductID\":null,\"actualProvider\":null,\"automaticRetry\":false,\"automaticSuccessor\":false,\"GCPWrites\":false,\"NotesCalls\":0,\"appCalls\":0,\"signCalls\":0,\"uploadCalls\":0,\"keychainChanges\":false,\"originalReleaseObserverInvoked\":false,\"metadataCapScope\":\"All persisted control and response file logical bytes; separate combined allocated-byte cap also includes directory allocation\",\"transportAttempt\":\"preentry-closure-02\",\"earlyFailureClosure\":{\"metadataProbeLimitSeconds\":4,\"privateOwnedProbeGroups\":true,\"entryAndTerminalViaProviderStdout\":true,\"independentKnownScopeOnly\":true,\"payloadAcceptance\":false,\"noDeadlineReset\":true},\"previousFailedAttempt\":{\"sourceCommit\":\"4cfaa2b7b40a54749d89d93722b953c4713dbc1c\",\"actualCommit\":\"9ec80c45e691e7f702e6a3cb6708e865cd8b5df2\",\"directory\":\"Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/xcode-cloud-ciproduct-read-01/actual-01\",\"providerSHA256\":\"6da64f76927977a7962839b932c990bf0b6b3b62b93c34d80aea43bae55431e4\",\"actualSHA256\":\"79461c17f2e4b9e743b60093a1ab0418d7c542804342fcac797df647512e3140\",\"lateKnownScopeSHA256\":\"61086008307c1499bf09fd396a0a478dc1dcebb482c2e4aacc1bb285c67345b9\",\"originalTimelyFULL\":false,\"originalGETAccepted\":false,\"originalAuthorityConsumed\":true,\"successorAuthority\":null}}")
AD=json.loads("{\"schema\":\"NotebookASCCiProductAdmission.v1\",\"rootAllocationConfirmed\":true,\"owner\":\"/root/apple_notes_sync\",\"phase\":\"asc-xcode-cloud-ciproduct-read-01\",\"directProvider\":true,\"GCPWrites\":false,\"rootAdmissionReference\":\"ROOT-MAC1-ASC-CIPRODUCT-BBBE-02-3ffe18bd\",\"sourceReviewReference\":\"Root exactbbbe3bf48627ce49378118bbf58a5392a1182198 review, Storage45checks/five inverses SOURCE_GO; executor six fixed operational bytes rehashed. Prior4cfa failure preserved9ec80.\",\"peerJoinReference\":\"Main saved context sxc_FDMPKFBF revision215 freshly read2026-12-12T19:00:19.227Z, active host/native operations null. Exact Main734e retained groups returned; own9ec80 late known-scope return accepted with no original FULL or escaped/global claim. Both unresolved reservations remain charged. Root explicitly accepts this basis; fresh original process/capacity/identity/path guards decide. GCP transport requests remain unknown/unreplayed.\",\"peerScopes\":[{\"owner\":\"ordinary\",\"RAMBytes\":536870912,\"NEWBytes\":536870912},{\"owner\":\"unresolved SDK reservation\",\"RAMBytes\":268435456,\"NEWBytes\":4194304,\"status\":\"UNKNOWN_RETAINED_CONSERVATIVELY\"},{\"owner\":\"unresolved Mini reservation\",\"RAMBytes\":268435456,\"NEWBytes\":4194304,\"status\":\"UNKNOWN_RETAINED_CONSERVATIVELY\"},{\"owner\":\"Main current recorded operations\",\"RAMBytes\":0,\"NEWBytes\":0,\"evidence\":\"Saved ownercontext215 null operations plus own-group734e; no all-host-idle claim.\"},{\"owner\":\"Notebook other operations\",\"RAMBytes\":0,\"NEWBytes\":0,\"evidence\":\"Own9ec80 known tuple returned late; no other Mac operation. Import/Mac2 unentered; all unknown reservations above remain.\"}],\"peerAdditionalBudgetBytes\":545259520,\"peerAdditionalRAMBytes\":1073741824,\"createdAtUTC\":\"2026-12-12T19:00:52.968+00:00\",\"startByUTC\":\"2026-12-12T19:01:22.968+00:00\",\"absoluteDeadlineUTC\":\"2026-12-12T19:01:52.968+00:00\",\"planCanonicalSHA256\":\"fea7b7aaa6f7a567a9faa92545ae6c8a25496fe79fb3938b884c3b6ca9dfd91b\",\"callerContract\":{\"prefix\":[\"/bin/launchctl\",\"asuser\",\"501\",\"/usr/bin/sudo\",\"-n\",\"-H\",\"-u\",\"m1\"],\"userUID\":501,\"userGID\":20,\"environmentLoader\":\"/Users/m1/.config/apple-signing/env.sh\",\"pythonPath\":\"/usr/bin/python3\",\"keychainUnlock\":false,\"authRefresh\":false,\"NotesCallerPermissionPortabilityClaim\":false},\"getAttemptsMax\":1,\"writesMax\":0,\"automaticRetry\":false,\"automaticSuccessor\":false,\"transportAttempt\":\"preentry-closure-02\"}")
OPAQUE=json.loads("{\"asc_ci_product_read.py\":{\"bytes\":7843,\"base64\":\"IiIiT25lIHJlYWQtb25seSBBU0MgY2lQcm9kdWN0IHJlcXVlc3QgdXNpbmcgdGhlIGV4aXN0aW5nIGluc3RhbGxlZCByZWxlYXNlIGNyZWRlbnRpYWxzLiIiIgpmcm9tIHBhdGhsaWIgaW1wb3J0IFBhdGgKaW1wb3J0IG9zLHN5cyxqc29uLHRpbWUsaGFzaGxpYixzdGF0LGRhdGV0aW1lLHJlc291cmNlLHNpZ25hbCx1cmxsaWIucmVxdWVzdCx1cmxsaWIuZXJyb3IKc3lzLmRvbnRfd3JpdGVfYnl0ZWNvZGU9VHJ1ZQpSPVBhdGgoc3lzLmFyZ3ZbMV0pO1A9anNvbi5sb2FkcygoUi8nY29udHJvbC9QTEFOLmFjdHVhbC5qc29uJykucmVhZF9ieXRlcygpKTtBPWpzb24ubG9hZHMoKFIvJ2NvbnRyb2wvQURNSVNTSU9OLmFjdHVhbC5qc29uJykucmVhZF9ieXRlcygpKTtFPVIvJ3Jlc3BvbnNlJwpFTkQ9ZGF0ZXRpbWUuZGF0ZXRpbWUuZnJvbWlzb2Zvcm1hdChBWydhYnNvbHV0ZURlYWRsaW5lVVRDJ10pLnRpbWVzdGFtcCgpLTIwCmRlZiB1dGMoKTpyZXR1cm4gZGF0ZXRpbWUuZGF0ZXRpbWUubm93KGRhdGV0aW1lLnRpbWV6b25lLnV0YykuaXNvZm9ybWF0KCkKZGVmIHB1dChuYW1lLGIpOgogaWYgbm90IGlzaW5zdGFuY2UoYixieXRlcyk6Yj0oanNvbi5kdW1wcyhiLGVuc3VyZV9hc2NpaT1GYWxzZSxpbmRlbnQ9Mixzb3J0X2tleXM9VHJ1ZSkrJ1xuJykuZW5jb2RlKCkKIGFzc2VydCBsZW4oYik8PVBbJ3Jlc3BvbnNlQ2FwQnl0ZXMnXQogcD1FL25hbWUKIHdpdGggcC5vcGVuKCd4YicpIGFzIGY6Zi53cml0ZShiKTtmLmZsdXNoKCk7b3MuZnN5bmMoZi5maWxlbm8oKSkKIG9zLmNobW9kKHAsMG82MDApCiByZXR1cm4gaGFzaGxpYi5zaGEyNTYoYikuaGV4ZGlnZXN0KCkKZGVmIG1ldGFkYXRhKHBhdGgpOgogcD1QYXRoKHBhdGgpCiBmb3IgcSBpbiAocCwqcC5wYXJlbnRzKTphc3NlcnQgbm90IHN0YXQuU19JU0xOSyhxLmxzdGF0KCkuc3RfbW9kZSkKIHM9cC5sc3RhdCgpO2Fzc2VydCBzdGF0LlNfSVNSRUcocy5zdF9tb2RlKSBhbmQgKHMuc3RfdWlkLHMuc3RfZ2lkKT09KDUwMSwyMCkgYW5kIHMuc3Rfbmxpbms9PTEKIHJldHVybiB7J2RldmljZSc6cy5zdF9kZXYsJ2lub2RlJzpzLnN0X2lubywnbW9kZSc6c3RhdC5TX0lNT0RFKHMuc3RfbW9kZSksJ3VpZCc6cy5zdF91aWQsJ2dpZCc6cy5zdF9naWQsJ25saW5rJzpzLnN0X25saW5rLCdieXRlcyc6cy5zdF9zaXplLCdtdGltZU5TJzpzLnN0X210aW1lX25zLCdjdGltZU5TJzpzLnN0X2N0aW1lX25zfQphc3NlcnQgb3MuZ2V0dWlkKCk9PW9zLmdldGV1aWQoKT09NTAxIGFuZCBvcy5nZXRnaWQoKT09MjAgYW5kIG9zLmVudmlyb24uZ2V0KCdIT01FJyk9PScvVXNlcnMvbTEnCmFzc2VydCBQWydlbmRwb2ludCddPT0naHR0cHM6Ly9hcGkuYXBwc3RvcmVjb25uZWN0LmFwcGxlLmNvbS92MS9hcHBzLzY4NDA0ODM2NTIvY2lQcm9kdWN0Jwphc3NlcnQgQVsnZ2V0QXR0ZW1wdHNNYXgnXT09MSBhbmQgQVsnd3JpdGVzTWF4J109PTAgYW5kIEFbJ3Jvb3RBbGxvY2F0aW9uQ29uZmlybWVkJ10gaXMgVHJ1ZQplbnRyeT17J3NjaGVtYSc6J05vdGVib29rQVNDQ2lQcm9kdWN0RW50cnkudjEnLCdhdCc6dXRjKCksJ3BpZCc6b3MuZ2V0cGlkKCksJ3BnaWQnOm9zLmdldHBncnAoKSwndWlkJzpvcy5nZXR1aWQoKSwnbWV0aG9kJzonR0VUJywnZW5kcG9pbnQnOlBbJ2VuZHBvaW50J10sJ2FkbWlzc2lvblNIQTI1Nic6aGFzaGxpYi5zaGEyNTYoKFIvJ2NvbnRyb2wvQURNSVNTSU9OLmFjdHVhbC5qc29uJykucmVhZF9ieXRlcygpKS5oZXhkaWdlc3QoKX0KcHV0KCdFTlRSWS5qc29uJyxlbnRyeSkKcj17J3NjaGVtYSc6J05vdGVib29rQVNDQ2lQcm9kdWN0UmVzdWx0LnYxJywnYXQnOnV0YygpLCdwaWQnOm9zLmdldHBpZCgpLCdwZ2lkJzpvcy5nZXRwZ3JwKCksJ291dGNvbWUnOidGQUlMRURfT1JfVU5LTk9XTicsJ2dldEF0dGVtcHRzJzowLCdodHRwU3RhdHVzJzpOb25lLCdyZXNwb25zZVBhdGgnOk5vbmUsJ3Jlc3BvbnNlU0hBMjU2JzpOb25lLCdyZXNwb25zZUJ5dGVzJzpOb25lLCdyZXNwb25zZUNvbXBsZXRlJzpGYWxzZSwncHJvZHVjdElEJzpOb25lLCdwcm9kdWN0QWNjZXNzaWJsZSc6RmFsc2UsJ3dyaXRlcyc6MCwnY3JlZGVudGlhbHNQcmludGVkJzpGYWxzZSwndG9rZW5QZXJzaXN0ZWQnOkZhbHNlLCdhdXRvbWF0aWNSZXRyeSc6RmFsc2UsJ2F1dG9tYXRpY1N1Y2Nlc3Nvcic6RmFsc2V9CmNvbXBsZXRlPUZhbHNlCnRyeToKIGFzc2VydCB0aW1lLnRpbWUoKTxFTkQKIHNvdXJjZT1QYXRoKFBbJ29yaWdpbmFsT2JzZXJ2ZXJQYXRoJ10pO2JlZm9yZT1tZXRhZGF0YShzb3VyY2UpO3Jhdz1zb3VyY2UucmVhZF9ieXRlcygpCiBhc3NlcnQgaGFzaGxpYi5zaGEyNTYocmF3KS5oZXhkaWdlc3QoKT09UFsnb3JpZ2luYWxPYnNlcnZlclNIQTI1NiddIGFuZCBtZXRhZGF0YShzb3VyY2UpPT1iZWZvcmUKIGVudl9iZWZvcmU9bWV0YWRhdGEoUFsnZW52aXJvbm1lbnRMb2FkZXInXSkKIGltcG9ydCBqd3QKICMgRXhhY3Qgb3JpZ2luYWwgb2JzZXJ2ZV9yZWxlYXNlX2J1aWxkLnB5IHRva2VuIGNvbnN0cnVjdGlvbjsgdG9rZW4gc3RheXMgb25seSBpbiBtZW1vcnkuCiBub3c9aW50KHRpbWUudGltZSgpKQogdG9rZW49and0LmVuY29kZSh7ImlzcyI6b3MuZW52aXJvblsiQVNDX0lTU1VFUl9JRCJdLCJpYXQiOm5vdy0xMCwiZXhwIjpub3crMzAwLCJhdWQiOiJhcHBzdG9yZWNvbm5lY3QtdjEifSxQYXRoKG9zLmVudmlyb25bIkFTQ19LRVlfUEFUSCJdKS5yZWFkX3RleHQoKSxhbGdvcml0aG09IkVTMjU2IixoZWFkZXJzPXsia2lkIjpvcy5lbnZpcm9uWyJBU0NfS0VZX0lEIl0sInR5cCI6IkpXVCJ9KQogY2xhc3MgTm9SZWRpcmVjdCh1cmxsaWIucmVxdWVzdC5IVFRQUmVkaXJlY3RIYW5kbGVyKToKICBkZWYgcmVkaXJlY3RfcmVxdWVzdChzZWxmLHJlcSxmcCxjb2RlLG1zZyxoZWFkZXJzLG5ld3VybCk6cmV0dXJuIE5vbmUKIHJlcT11cmxsaWIucmVxdWVzdC5SZXF1ZXN0KFBbJ2VuZHBvaW50J10saGVhZGVycz17J0F1dGhvcml6YXRpb24nOidCZWFyZXIgJyt0b2tlbn0sbWV0aG9kPSdHRVQnKQogb3BlbmVyPXVybGxpYi5yZXF1ZXN0LmJ1aWxkX29wZW5lcihOb1JlZGlyZWN0KCkpCiB0aW1lb3V0PW1pbigzMCxFTkQtdGltZS50aW1lKCkpO2Fzc2VydCB0aW1lb3V0PjAKIHB1dCgnR0VULUlOVEVOVC5qc29uJyx7J2F0Jzp1dGMoKSwnbWV0aG9kJzonR0VUJywnZW5kcG9pbnQnOlBbJ2VuZHBvaW50J10sJ2F0dGVtcHQnOjEsJ3RpbWVvdXRTZWNvbmRzJzp0aW1lb3V0LCdyZXF1ZXN0SGVhZGVyc1ByaW50ZWQnOkZhbHNlfSkKIHRpbWVvdXQ9bWluKHRpbWVvdXQsRU5ELXRpbWUudGltZSgpKTthc3NlcnQgdGltZW91dD4wCiBwcmV2aW91c190aW1lcj1zaWduYWwuZ2V0aXRpbWVyKHNpZ25hbC5JVElNRVJfUkVBTCkKIGFzc2VydCBwcmV2aW91c190aW1lcj09KDAuMCwwLjApLCdObyBwcmVleGlzdGluZyByZXF1ZXN0IHRpbWVyIG1heSBiZSBkaXNwbGFjZWQnCiBkZWYgcmVxdWVzdF90aW1lb3V0KHNpZ251bSxmcmFtZSk6cmFpc2UgVGltZW91dEVycm9yKCdTaW5nbGUgQVNDIEdFVCBleGNlZWRlZCBpdHMgdG90YWwgd2FsbC10aW1lIGxpbWl0JykKIHByZXZpb3VzX2hhbmRsZXI9c2lnbmFsLnNpZ25hbChzaWduYWwuU0lHQUxSTSxyZXF1ZXN0X3RpbWVvdXQpCiByZXF1ZXN0X3N0YXJ0ZWQ9dGltZS5tb25vdG9uaWMoKQogci51cGRhdGUocmVxdWVzdFN0YXJ0ZWRBdD11dGMoKSxyZXF1ZXN0VGltZW91dFNlY29uZHM9dGltZW91dCkKIHRyeToKICBzaWduYWwuc2V0aXRpbWVyKHNpZ25hbC5JVElNRVJfUkVBTCx0aW1lb3V0KQogIHJbJ2dldEF0dGVtcHRzJ109MQogIHRyeToKICAgcmVzcG9uc2U9b3BlbmVyLm9wZW4ocmVxLHRpbWVvdXQ9dGltZW91dCkKICBleGNlcHQgdXJsbGliLmVycm9yLkhUVFBFcnJvciBhcyBleGM6CiAgIHJlc3BvbnNlPWV4YwogIHdpdGggcmVzcG9uc2U6CiAgIHN0YXR1cz1pbnQocmVzcG9uc2UuY29kZSk7clsnaHR0cFN0YXR1cyddPXN0YXR1cwogICBsZW5ndGhzPXJlc3BvbnNlLmhlYWRlcnMuZ2V0X2FsbCgnQ29udGVudC1MZW5ndGgnLFtdKQogICByWydjb250ZW50TGVuZ3RoSGVhZGVyQ291bnQnXT1sZW4obGVuZ3RocykKICAgYXNzZXJ0IGxlbihsZW5ndGhzKTw9MSwnTXVsdGlwbGUgQ29udGVudC1MZW5ndGggaGVhZGVycyBhcmUgdW5xdWFsaWZpZWQnCiAgIGRlY2xhcmVkPU5vbmUKICAgaWYgbGVuZ3RoczoKICAgIHZhbHVlPWxlbmd0aHNbMF0uc3RyaXAoJyBcdCcpCiAgICBhc3NlcnQgdmFsdWUgYW5kIGFsbCgnMCc8PWM8PSc5JyBmb3IgYyBpbiB2YWx1ZSksJ01hbGZvcm1lZCBDb250ZW50LUxlbmd0aCcKICAgIGRlY2xhcmVkPWludCh2YWx1ZSkKICAgIGFzc2VydCBkZWNsYXJlZDw9UFsncmVzcG9uc2VDYXBCeXRlcyddLCdEZWNsYXJlZCByZXNwb25zZSBleGNlZWRzIHRoZSBjb21wbGV0ZS1ib2R5IGNhcCcKICAgclsnZGVjbGFyZWRDb250ZW50TGVuZ3RoJ109ZGVjbGFyZWQKICAgYm9keT1yZXNwb25zZS5yZWFkKFBbJ3Jlc3BvbnNlQ2FwQnl0ZXMnXSsxKQogICByWydvYnNlcnZlZFJlc3BvbnNlQnl0ZXMnXT1sZW4oYm9keSkKICAgYXNzZXJ0IGxlbihib2R5KTw9UFsncmVzcG9uc2VDYXBCeXRlcyddLCdDb21wbGV0ZSByZXNwb25zZSBleGNlZWRzIGV4cGxpY2l0IGxvY2FsIDEyOEtpQiBlbnZlbG9wZScKICAgYXNzZXJ0IGRlY2xhcmVkIGlzIE5vbmUgb3IgbGVuKGJvZHkpPT1kZWNsYXJlZCwnRGVjbGFyZWQgcmVzcG9uc2UgbGVuZ3RoIGRvZXMgbm90IG1hdGNoIGNvbXBsZXRlIGJ5dGVzJwogICByWydjb250ZW50TGVuZ3RoVmFsaWRhdGVkJ109VHJ1ZQogZmluYWxseToKICBzaWduYWwuc2V0aXRpbWVyKHNpZ25hbC5JVElNRVJfUkVBTCwwKQogIHNpZ25hbC5zaWduYWwoc2lnbmFsLlNJR0FMUk0scHJldmlvdXNfaGFuZGxlcikKICBzaWduYWwuc2V0aXRpbWVyKHNpZ25hbC5JVElNRVJfUkVBTCwqcHJldmlvdXNfdGltZXIpCiAgZWxhcHNlZD10aW1lLm1vbm90b25pYygpLXJlcXVlc3Rfc3RhcnRlZAogIHIudXBkYXRlKHJlcXVlc3RFbGFwc2VkU2Vjb25kcz1lbGFwc2VkLHJlcXVlc3RXaXRoaW5UaW1lTGltaXQ9ZWxhcHNlZDw9dGltZW91dCkKIGFzc2VydCByWydyZXF1ZXN0V2l0aGluVGltZUxpbWl0J10sJ1NpbmdsZSBBU0MgR0VUIGV4Y2VlZGVkIGl0cyB0b3RhbCB3YWxsLXRpbWUgbGltaXQnCiByWydyZXNwb25zZVBhdGgnXT1zdHIoRS8nSFRUUC1SRVNQT05TRS5yYXcuanNvbicpO3JbJ3Jlc3BvbnNlU0hBMjU2J109cHV0KCdIVFRQLVJFU1BPTlNFLnJhdy5qc29uJyxib2R5KTtyWydyZXNwb25zZUJ5dGVzJ109bGVuKGJvZHkpO3JbJ3Jlc3BvbnNlQ29tcGxldGUnXT1UcnVlCiB0cnk6ZG9jPWpzb24ubG9hZHMoYm9keSkKIGV4Y2VwdCAoVmFsdWVFcnJvcixVbmljb2RlRGVjb2RlRXJyb3IpOmRvYz1Ob25lCiBwcm9kdWN0PU5vbmU7Y29kZXM9W10KIGlmIGlzaW5zdGFuY2UoZG9jLGRpY3QpIGFuZCBpc2luc3RhbmNlKGRvYy5nZXQoJ2Vycm9ycycpLGxpc3QpOgogIGZvciBlcnIgaW4gZG9jWydlcnJvcnMnXToKICAgaWYgaXNpbnN0YW5jZShlcnIsZGljdCkgYW5kIGlzaW5zdGFuY2UoZXJyLmdldCgnY29kZScpLHN0cikgYW5kIDA8bGVuKGVyclsnY29kZSddKTw9MjU2OmNvZGVzLmFwcGVuZChlcnJbJ2NvZGUnXSkKIGFzc2VydCBsZW4oY29kZXMpPD02NCwnQm91bmRlZCBjb21wbGV0ZSBlcnJvci1jb2RlIHN1bW1hcnknCiBwcmVmaXhlcz17Y29kZS5zcGxpdCgnLicsMSlbMF0gZm9yIGNvZGUgaW4gY29kZXN9CiBpZiAyMDA8PXN0YXR1czwzMDAgYW5kIGlzaW5zdGFuY2UoZG9jLGRpY3QpOgogIGNhbmRpZGF0ZT1kb2MuZ2V0KCdkYXRhJykKICBpZiBpc2luc3RhbmNlKGNhbmRpZGF0ZSxkaWN0KSBhbmQgY2FuZGlkYXRlLmdldCgndHlwZScpPT0nY2lQcm9kdWN0cycgYW5kIGlzaW5zdGFuY2UoY2FuZGlkYXRlLmdldCgnaWQnKSxzdHIpIGFuZCAwPGxlbihjYW5kaWRhdGVbJ2lkJ10pPD0yNTYgYW5kIGFsbChvcmQoYyk+PTMyIGFuZCBvcmQoYykhPTEyNyBmb3IgYyBpbiBjYW5kaWRhdGVbJ2lkJ10pOnByb2R1Y3Q9Y2FuZGlkYXRlWydpZCddCiBpZiBwcm9kdWN0Om91dGNvbWU9J0FDQ0VTU0lCTEVfRVhJU1RJTkdfQ0lfUFJPRFVDVCcKIGVsaWYgc3RhdHVzPT00MDE6b3V0Y29tZT0nQVVUSEVOVElDQVRJT05fTk9UX1FVQUxJRklFRCcKIGVsaWYgc3RhdHVzPT00MDM6b3V0Y29tZT0nQUNDRVNTX05PVF9RVUFMSUZJRUQnCiBlbGlmIHN0YXR1cz09NDA0IGFuZCAnUEFUSF9FUlJPUicgaW4gcHJlZml4ZXM6b3V0Y29tZT0nUkVRVUVTVF9QQVRIX0VSUk9SJwogZWxpZiBzdGF0dXM9PTQwNCBhbmQgJ05PVF9GT1VORCcgaW4gcHJlZml4ZXM6b3V0Y29tZT0nUkVRVUVTVEVEX1JFU09VUkNFX05PVF9GT1VORCcKIGVsaWYgc3RhdHVzPT00MDQ6b3V0Y29tZT0nVU5DTEFTU0lGSUVEX05PVF9GT1VORCcKIGVsaWYgc3RhdHVzPT00Mjk6b3V0Y29tZT0nUkFURV9MSU1JVEVEJwogZWxpZiA1MDA8PXN0YXR1czw9NTk5Om91dGNvbWU9J1VQU1RSRUFNX0VSUk9SX1VOS05PV04nCiBlbGlmIG5vdCBpc2luc3RhbmNlKGRvYyxkaWN0KTpvdXRjb21lPSdJTlZBTElEX1JFU1BPTlNFX1VOS05PV04nCiBlbHNlOm91dGNvbWU9J1VOUVVBTElGSUVEX1JFU1BPTlNFX1VOS05PV04nCiByLnVwZGF0ZShvdXRjb21lPW91dGNvbWUsZXJyb3JDb2Rlcz1jb2Rlcyxwcm9kdWN0SUQ9cHJvZHVjdCxwcm9kdWN0QWNjZXNzaWJsZT1ib29sKHByb2R1Y3QpLGFjY291bnRXaWRlUHJvZHVjdEFic2VuY2VQcm92ZW49RmFsc2UscmVsYXRpb25zaGlwTGlua3NGb2xsb3dlZD1GYWxzZSxyZXNwb25zZUxpbWl0UHJvdmVuYW5jZT0nRXhwbGljaXQgbG9jYWwgcGhhc2UgZW52ZWxvcGU7IG5vdCBhbiBBcHBsZS1kb2N1bWVudGVkIG51bWVyaWMgbGltaXQnKQogYXNzZXJ0IG1ldGFkYXRhKHNvdXJjZSk9PWJlZm9yZSBhbmQgaGFzaGxpYi5zaGEyNTYoc291cmNlLnJlYWRfYnl0ZXMoKSkuaGV4ZGlnZXN0KCk9PVBbJ29yaWdpbmFsT2JzZXJ2ZXJTSEEyNTYnXQogYXNzZXJ0IG1ldGFkYXRhKFBbJ2Vudmlyb25tZW50TG9hZGVyJ10pPT1lbnZfYmVmb3JlCiByLnVwZGF0ZShvcmlnaW5hbE9ic2VydmVyVW5jaGFuZ2VkPVRydWUsZW52aXJvbm1lbnRMb2FkZXJNZXRhZGF0YVVuY2hhbmdlZD1UcnVlLG93blBlYWtSU1NCeXRlcz1yZXNvdXJjZS5nZXRydXNhZ2UocmVzb3VyY2UuUlVTQUdFX1NFTEYpLnJ1X21heHJzcykKIGFzc2VydCByWydvd25QZWFrUlNTQnl0ZXMnXTw9UFsnb3duUkFNQnl0ZXMnXQogY29tcGxldGU9VHJ1ZQpleGNlcHQgQmFzZUV4Y2VwdGlvbiBhcyBleGM6CiByLnVwZGF0ZShvdXRjb21lPSdGQUlMRURfT1JfVU5LTk9XTicsZXJyb3JUeXBlPXR5cGUoZXhjKS5fX25hbWVfXyxlcnJvclN0YWdlPSdib3VuZGVkIEFTQyBHRVQgb3Igc291cmNlIHF1YWxpZmljYXRpb24nLHByb2R1Y3RJRD1Ob25lLHByb2R1Y3RBY2Nlc3NpYmxlPUZhbHNlKQpyLnVwZGF0ZShmaW5pc2hlZEF0PXV0YygpLHdpdGhpbkFjdGl2ZURlYWRsaW5lPXRpbWUudGltZSgpPD1FTkQpCmlmIG5vdCByWyd3aXRoaW5BY3RpdmVEZWFkbGluZSddOmNvbXBsZXRlPUZhbHNlO3IudXBkYXRlKG91dGNvbWU9J0ZBSUxFRF9PUl9VTktOT1dOJyxwcm9kdWN0SUQ9Tm9uZSxwcm9kdWN0QWNjZXNzaWJsZT1GYWxzZSkKclsnY29tcGxldGVkUmVhZCddPWNvbXBsZXRlCmRpZ2VzdD1wdXQoJ1JFU1VMVC5qc29uJyxyKQpwcmludChqc29uLmR1bXBzKHsncGhhc2UnOidBU0NfUkVBRF9URVJNSU5BTCcsJ3Jlc3VsdFNIQTI1Nic6ZGlnZXN0LCdyZXN1bHQnOnJ9LGVuc3VyZV9hc2NpaT1GYWxzZSksZmx1c2g9VHJ1ZSkKc3lzLmV4aXQoMCBpZiBjb21wbGV0ZSBlbHNlIDEpCg==\"},\"ASC-PHYSICAL.template.py\":{\"bytes\":5247,\"base64\":\"IiIiU2luZ2xlIEFTQyBHRVQgaW5kZXBlbmRlbnQgcGh5c2ljYWwgcmV0dXJuOyBubyBuZXR3b3JrIG9yIGNyZWRlbnRpYWwgcmVhZC4iIiIKaW1wb3J0IGJhc2U2NCxkYXRldGltZSxoYXNobGliLGpzb24sb3MscGF0aGxpYixzb2NrZXQsc3RhdCxzdWJwcm9jZXNzLHRpbWUKUkVRVUVTVD1ST09UX0ZJTExfQVNDX1BIWVNJQ0FMX1JFUVVFU1QKUExBTj1ST09UX0ZJTExfQVNDX1BMQU4KUD1wYXRobGliLlBhdGgKbm93PWxhbWJkYTpkYXRldGltZS5kYXRldGltZS5ub3coZGF0ZXRpbWUudGltZXpvbmUudXRjKS5pc29mb3JtYXQoKQpoPWxhbWJkYSBiOmhhc2hsaWIuc2hhMjU2KGIpLmhleGRpZ2VzdCgpCmRlZiByZWFkX3JhdyhwYXRoLGxpbWl0KToKICAgIHA9UChwYXRoKQogICAgYXNzZXJ0IGFsbChub3QgcS5pc19zeW1saW5rKCkgZm9yIHEgaW4gKHAsKnAucGFyZW50cykpCiAgICBmZD1vcy5vcGVuKHAsb3MuT19SRE9OTFl8b3MuT19OT0ZPTExPVykKICAgIHRyeToKICAgICAgICBzPW9zLmZzdGF0KGZkKQogICAgICAgIGFzc2VydCBzdGF0LlNfSVNSRUcocy5zdF9tb2RlKSBhbmQgcy5zdF91aWQ9PTUwMSBhbmQgcy5zdF9naWQ9PTIwIGFuZCBzLnN0X25saW5rPT0xIGFuZCBzLnN0X3NpemU8PWxpbWl0CiAgICAgICAgd2l0aCBvcy5mZG9wZW4ob3MuZHVwKGZkKSwicmIiKSBhcyBmOmI9Zi5yZWFkKGxpbWl0KzEpCiAgICAgICAgdD1vcy5mc3RhdChmZCkKICAgICAgICBhc3NlcnQgKHMuc3RfZGV2LHMuc3RfaW5vLHMuc3Rfc2l6ZSxzLnN0X210aW1lX25zLHMuc3RfY3RpbWVfbnMpPT0odC5zdF9kZXYsdC5zdF9pbm8sdC5zdF9zaXplLHQuc3RfbXRpbWVfbnMsdC5zdF9jdGltZV9ucykgYW5kIGxlbihiKT09cy5zdF9zaXplCiAgICAgICAgcmV0dXJuIGIKICAgIGZpbmFsbHk6b3MuY2xvc2UoZmQpCgphc3NlcnQgb3MuZ2V0dWlkKCk9PTAgYW5kIHNvY2tldC5nZXRob3N0bmFtZSgpPT1QTEFOWyJob3N0bmFtZSJdCmFzc2VydCBSRVFVRVNUWyJlbnRyeVRlcm1pbmFsT2JzZXJ2ZWQiXSBpcyBUcnVlClI9UChQTEFOWyJydW5Sb290Il0pO1E9Ui8iY29udHJvbCI7RT1SLyJyZXNwb25zZSIKYWRyYXc9cmVhZF9yYXcoUS8iQURNSVNTSU9OLmFjdHVhbC5qc29uIiwzMjc2OCk7YXNzZXJ0IGgoYWRyYXcpPT1SRVFVRVNUWyJhZG1pc3Npb25TSEEyNTYiXQphZD1qc29uLmxvYWRzKGFkcmF3KTthc3NlcnQgYWRbInJvb3RBbGxvY2F0aW9uQ29uZmlybWVkIl0gaXMgVHJ1ZSBhbmQgYWRbInBoYXNlIl09PSJhc2MteGNvZGUtY2xvdWQtY2lwcm9kdWN0LXJlYWQtMDEiCmFzc2VydCBhZFsiZ2V0QXR0ZW1wdHNNYXgiXT09MSBhbmQgYWRbIndyaXRlc01heCJdPT0wCmVudHJ5PWpzb24ubG9hZHMocmVhZF9yYXcoRS8iRU5UUlkuanNvbiIsNjU1MzYpKTtyYXdyPXJlYWRfcmF3KEUvIlJFU1VMVC5qc29uIiw2NTUzNik7cj1qc29uLmxvYWRzKHJhd3IpCmFzc2VydCBoKHJhd3IpPT1SRVFVRVNUWyJyZXN1bHRTSEEyNTYiXQphc3NlcnQgZW50cnlbInNjaGVtYSJdPT0iTm90ZWJvb2tBU0NDaVByb2R1Y3RFbnRyeS52MSIgYW5kIHJbInNjaGVtYSJdPT0iTm90ZWJvb2tBU0NDaVByb2R1Y3RSZXN1bHQudjEiCmFzc2VydCBlbnRyeVsiYWRtaXNzaW9uU0hBMjU2Il09PVJFUVVFU1RbImFkbWlzc2lvblNIQTI1NiJdIGFuZCBlbnRyeVsidWlkIl09PTUwMQphc3NlcnQgZW50cnlbInBpZCJdPT1yWyJwaWQiXSBhbmQgZW50cnlbInBnaWQiXT09clsicGdpZCJdIGFuZCBlbnRyeVsibWV0aG9kIl09PSJHRVQiIGFuZCBlbnRyeVsiZW5kcG9pbnQiXT09UExBTlsiZW5kcG9pbnQiXQphc3NlcnQgclsiZ2V0QXR0ZW1wdHMiXSBpbiAoMCwxKSBhbmQgclsid3JpdGVzIl09PTAgYW5kIHJbImNyZWRlbnRpYWxzUHJpbnRlZCJdIGlzIEZhbHNlIGFuZCByWyJ0b2tlblBlcnNpc3RlZCJdIGlzIEZhbHNlIGFuZCByWyJhdXRvbWF0aWNSZXRyeSJdIGlzIEZhbHNlIGFuZCByWyJhdXRvbWF0aWNTdWNjZXNzb3IiXSBpcyBGYWxzZQppZiByWyJnZXRBdHRlbXB0cyJdOgogaW50ZW50PWpzb24ubG9hZHMocmVhZF9yYXcoRS8iR0VULUlOVEVOVC5qc29uIiw4MTkyKSk7YXNzZXJ0IGludGVudFsibWV0aG9kIl09PSJHRVQiIGFuZCBpbnRlbnRbImVuZHBvaW50Il09PVBMQU5bImVuZHBvaW50Il0gYW5kIGludGVudFsiYXR0ZW1wdCJdPT0xIGFuZCBpbnRlbnRbInJlcXVlc3RIZWFkZXJzUHJpbnRlZCJdIGlzIEZhbHNlCmlmIHJbInJlc3BvbnNlQ29tcGxldGUiXToKIGJvZHk9cmVhZF9yYXcoRS8iSFRUUC1SRVNQT05TRS5yYXcuanNvbiIsUExBTlsicmVzcG9uc2VDYXBCeXRlcyJdKTthc3NlcnQgbGVuKGJvZHkpPT1yWyJyZXNwb25zZUJ5dGVzIl0gYW5kIGgoYm9keSk9PXJbInJlc3BvbnNlU0hBMjU2Il0KIGlmIHJbInByb2R1Y3RBY2Nlc3NpYmxlIl06CiAgZG9jPWpzb24ubG9hZHMoYm9keSk7YXNzZXJ0IGRvY1siZGF0YSJdWyJ0eXBlIl09PSJjaVByb2R1Y3RzIiBhbmQgZG9jWyJkYXRhIl1bImlkIl09PXJbInByb2R1Y3RJRCJdIGFuZCAyMDA8PXJbImh0dHBTdGF0dXMiXTwzMDAKYXNzZXJ0IG5vdCByWyJwcm9kdWN0QWNjZXNzaWJsZSJdIG9yIChyWyJjb21wbGV0ZWRSZWFkIl0gaXMgVHJ1ZSBhbmQgclsiZ2V0QXR0ZW1wdHMiXT09MSBhbmQgclsicmVzcG9uc2VDb21wbGV0ZSJdIGlzIFRydWUgYW5kIFJFUVVFU1RbImVudHJ5RGlyZWN0Q2hpbGRFeGl0Q29kZSJdPT0wIGFuZCBSRVFVRVNUWyJlbnRyeVdhc1N0b3BwZWQiXSBpcyBGYWxzZSkKcGlkcz17UkVRVUVTVFsiZW50cnlQSUQiXSxlbnRyeVsicGlkIl19O3Bncz17UkVRVUVTVFsiZW50cnlQR0lEIl0sZW50cnlbInBnaWQiXX0Kc2FtcGxlcz1bXQpmb3IgaSBpbiByYW5nZSgyKToKIGxlZnQ9UkVRVUVTVFsiZGVhZGxpbmVFcG9jaCJdLXRpbWUudGltZSgpO2Fzc2VydCBsZWZ0PjAKIHE9c3VicHJvY2Vzcy5ydW4oWyIvYmluL3BzIiwiLWF4byIsInBpZD0scGdpZD0iXSxjYXB0dXJlX291dHB1dD1UcnVlLHRleHQ9VHJ1ZSx0aW1lb3V0PW1pbig0LGxlZnQpKQogYXNzZXJ0IHEucmV0dXJuY29kZT09MCBhbmQgbGVuKHEuc3Rkb3V0LmVuY29kZSgpKStsZW4ocS5zdGRlcnIuZW5jb2RlKCkpPD1QTEFOWyJtZXRhZGF0YVBTQ2FwQnl0ZXMiXQogcm93cz1bXQogZm9yIGxpbmUgaW4gcS5zdGRvdXQuc3BsaXRsaW5lcygpOgogIHM9bGluZS5zcGxpdCgpO2Fzc2VydCBsZW4ocyk9PTIKICBpZiBpbnQoc1swXSkgaW4gcGlkcyBvciBpbnQoc1sxXSkgaW4gcGdzOnJvd3MuYXBwZW5kKFtpbnQoc1swXSksaW50KHNbMV0pXSkKIHNhbXBsZXMuYXBwZW5kKHsiYXRVVEMiOm5vdygpLCJyZW1haW5pbmciOnJvd3N9KTthc3NlcnQgbm90IHJvd3MKIGlmIGk9PTA6CiAgYXNzZXJ0IFJFUVVFU1RbImRlYWRsaW5lRXBvY2giXS10aW1lLnRpbWUoKT41CiAgdGltZS5zbGVlcCg1KQpmb3IgbmFtZSx3YW50IGluIFBMQU5bImNvbnRyb2xzIl0uaXRlbXMoKTphc3NlcnQgaChyZWFkX3JhdyhRL25hbWUsNjU1MzYpKT09d2FudAphc3NlcnQgaChyZWFkX3JhdyhQTEFOWyJvcmlnaW5hbE9ic2VydmVyUGF0aCJdLDY1NTM2KSk9PVBMQU5bIm9yaWdpbmFsT2JzZXJ2ZXJTSEEyNTYiXQpsb2FkZXI9UChQTEFOWyJlbnZpcm9ubWVudExvYWRlciJdKQpmb3IgcCBpbiAobG9hZGVyLCpsb2FkZXIucGFyZW50cyk6YXNzZXJ0IG5vdCBwLmlzX3N5bWxpbmsoKQpzPWxvYWRlci5sc3RhdCgpCmN1cnJlbnQ9eyJkZXZpY2UiOnMuc3RfZGV2LCJpbm9kZSI6cy5zdF9pbm8sIm1vZGUiOnN0YXQuU19JTU9ERShzLnN0X21vZGUpLCJ1aWQiOnMuc3RfdWlkLCJnaWQiOnMuc3RfZ2lkLCJubGluayI6cy5zdF9ubGluaywiYnl0ZXMiOnMuc3Rfc2l6ZSwibXRpbWVOUyI6cy5zdF9tdGltZV9ucywiY3RpbWVOUyI6cy5zdF9jdGltZV9uc30KaW5pdGlhbD1qc29uLmxvYWRzKHJlYWRfcmF3KFEvIkRJUkVDVC1BRE1JU1NJT04uanNvbiIsMzI3NjgpKVsiZW52aXJvbm1lbnRMb2FkZXJNZXRhZGF0YUJlZm9yZSJdCmFzc2VydCBjdXJyZW50PT1pbml0aWFsCmFzc2VydCB0aW1lLnRpbWUoKTxSRVFVRVNUWyJkZWFkbGluZUVwb2NoIl0Kb3V0PXsic2NoZW1hIjoiTm90ZWJvb2tBU0NDaVByb2R1Y3RQaHlzaWNhbENsb3N1cmUudjEiLCJhdFVUQyI6bm93KCksIm91dGNvbWUiOiJGVUxMX1BIWVNJQ0FMX1JFVFVSTiIsInJlc3VsdFNIQTI1NiI6aChyYXdyKSwiY2FsbGVyT3V0Y29tZSI6clsib3V0Y29tZSJdLCJodHRwU3RhdHVzIjpyWyJodHRwU3RhdHVzIl0sInByb2R1Y3RBY2Nlc3NpYmxlRnJvbUNhbGxlciI6clsicHJvZHVjdEFjY2Vzc2libGUiXSwicGlkcyI6c29ydGVkKHBpZHMpLCJwZ2lkcyI6c29ydGVkKHBncyksInNhbXBsZXMiOnNhbXBsZXMsImVudHJ5RGlyZWN0Q2hpbGRFeGl0Q29kZSI6UkVRVUVTVFsiZW50cnlEaXJlY3RDaGlsZEV4aXRDb2RlIl0sImVudHJ5V2FzU3RvcHBlZCI6UkVRVUVTVFsiZW50cnlXYXNTdG9wcGVkIl0sIm9yaWdpbmFsT2JzZXJ2ZXJBbmRDb250cm9sc1VuY2hhbmdlZCI6VHJ1ZSwiZW52aXJvbm1lbnRMb2FkZXJNZXRhZGF0YVVuY2hhbmdlZCI6VHJ1ZSwiY3JlZGVudGlhbENvbnRlbnRzUmVhZEJ5T2JzZXJ2ZXIiOkZhbHNlLCJ3cml0ZXMiOjAsImF1dG9tYXRpY1N1Y2Nlc3NvciI6RmFsc2UsImFic29sdXRlRGVhZGxpbmVVVEMiOmFkWyJhYnNvbHV0ZURlYWRsaW5lVVRDIl19CnJhd3A9KGpzb24uZHVtcHMob3V0LGVuc3VyZV9hc2NpaT1GYWxzZSxpbmRlbnQ9MikrIlxuIikuZW5jb2RlKCk7YXNzZXJ0IGxlbihyYXdwKTw9MzI3NjgKcGF0aD1FLyJQSFlTSUNBTC1DTE9TVVJFLmpzb24iCndpdGggcGF0aC5vcGVuKCJ4YiIpIGFzIGY6Zi53cml0ZShyYXdwKTtmLmZsdXNoKCk7b3MuZnN5bmMoZi5maWxlbm8oKSkKb3MuY2hvd24ocGF0aCw1MDEsMjApO29zLmNobW9kKHBhdGgsMG82MDApCnByaW50KGpzb24uZHVtcHMoeyJwaGFzZSI6IlBIWVNJQ0FMX1RFUk1JTkFMIiwicGF0aCI6c3RyKHBhdGgpLCJvdXRjb21lIjpvdXRbIm91dGNvbWUiXSwic2hhMjU2IjpoKHJhd3ApLCJyZXN1bHRTSEEyNTYiOmgocmF3ciksImJ5dGVzIjpsZW4ocmF3cCksInJhd1BoeXNpY2FsQmFzZTY0IjpiYXNlNjQuYjY0ZW5jb2RlKHJhd3ApLmRlY29kZSgpLCJyYXdSZXN1bHRCYXNlNjQiOmJhc2U2NC5iNjRlbmNvZGUocmF3cikuZGVjb2RlKCksImF0VVRDIjpvdXRbImF0VVRDIl0sIm1ldGFkYXRhT2JzZXJ2ZXJQSUQiOm9zLmdldHBpZCgpLCJtZXRhZGF0YU9ic2VydmVyUEdJRCI6b3MuZ2V0cGdycCgpfSksZmx1c2g9VHJ1ZSkK\"}}")
ad=AD
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["phase"]==PLAN["phase"]=="asc-xcode-cloud-ciproduct-read-01"
assert ad["transportAttempt"]==PLAN["transportAttempt"]=="preentry-closure-02"
assert ad["getAttemptsMax"]==1 and ad["writesMax"]==0 and ad["automaticRetry"] is False and ad["automaticSuccessor"] is False
assert ad["directProvider"] is True and ad["GCPWrites"] is False and ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["peerJoinReference"]
assert isinstance(ad["peerScopes"],list) and ad["callerContract"]==PLAN["callerContract"]
assert ad["planCanonicalSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp();active=end-20
assert 32<end-time.time()<=60 and end-datetime.datetime.fromisoformat(ad["createdAtUTC"]).timestamp()==60
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert PLAN["wholeSeconds"]==60 and PLAN["activeSeconds"]==40 and PLAN["closureReserveSeconds"]==20
assert PLAN["ownRAMBytes"]==268435456 and PLAN["ownNEWBytes"]==16777216 and PLAN["osDiskBytes"]==4294967296 and PLAN["osRAMBytes"]==2684354560
for key in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(ad[key]) is int and ad[key]>=536870912
R=Path(PLAN["runRoot"]);Q=R/"control";ev=Q;N=R/"response"
assert not os.path.lexists(R)
for p in (R.parent,*R.parent.parents):assert p.is_dir() and not p.is_symlink()
assert R.parent.stat().st_uid==501 and R.parent.stat().st_gid==20 and os.stat("/dev/console").st_uid==501
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_asc_identity",PLAN["identityModulePath"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]==os.getpid()
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","at":now(),"identity":provider,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"ASCGETOnly":True,"GCPWrites":False}),flush=True)
CAP=PLAN["metadataCapBytes"];RESERVE=64*1024
procs=[];probes=[];probe_rows=[];handles=[];local=[];mac_closure={};early_closure={}
def used():return sum(p.stat().st_size for root in (ev,N) if root.is_dir() for p in root.iterdir() if p.is_file())

def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original metadata cap, now inside the unchanged Mac forecast"
 assert allocated()+len(b)+4096<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 assert allocated()<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
 return hashlib.sha256(b).hexdigest()

def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)

def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)

def ownedargv(code):
 return ["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3","-c",code]

def jsonlines(path):
 found=[]
 for b in path.read_bytes().splitlines():
  try:found.append(json.loads(b))
  except (UnicodeDecodeError,json.JSONDecodeError):pass
 return found

def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass

def allocated():
 total=R.lstat().st_blocks*512 if os.path.lexists(R) else 0
 for root in (ev,N):
  if os.path.lexists(root):
   assert root.is_dir() and not root.is_symlink()
   total+=root.lstat().st_blocks*512
   for p in root.rglob("*"):
    assert not p.is_symlink()
    total+=p.lstat().st_blocks*512
 return total

def md(args,t=4,work=True):
 timeout=remaining(t,work);probe_end=time.monotonic()+timeout
 q=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 probes.append(q)
 row={"pid":q.pid,"pgid":q.pid,"at":now(),"command":args[0],"timeoutSeconds":timeout,"identity":None,"outputComplete":False}
 probe_rows.append(row)
 print(json.dumps({"phase":"OWNED_PROBE_ENTRY","providerPID":os.getpid(),"probe":row}),flush=True)
 try:
  row["identity"]=m.process_identity(q.pid)
  if row["identity"]:assert row["identity"]["pid"]==row["identity"]["pgid"]==q.pid
  allowance=probe_end-time.monotonic();assert allowance>0
  out,err=q.communicate(timeout=allowance)
  stdout=out.encode();stderr=err.encode()
  row.update(outputComplete=True,stdoutBytes=len(stdout),stderrBytes=len(stderr),stdoutSHA256=hashlib.sha256(stdout).hexdigest(),stderrSHA256=hashlib.sha256(stderr).hexdigest())
  limit=PLAN["metadataPSCapBytes"] if args[:2]==["/bin/ps","-axo"] else 262144
  assert q.returncode==0 and len(stdout)+len(stderr)<=limit,{"command":args[0],"returncode":q.returncode,"stdoutBytes":len(stdout),"stderrBytes":len(stderr),"limitBytes":limit}
  return out
 finally:
  if q.poll() is None:stop_local(q)
  row.update(finishedAt=now(),returncode=q.poll(),terminalObserved=q.poll() is not None)
  print(json.dumps({"phase":"OWNED_PROBE_TERMINAL","providerPID":os.getpid(),"probe":row}),flush=True)

def read_raw(path,limit):
    p=Path(path)
    assert all(not q.is_symlink() for q in (p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size<=limit
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read(limit+1)
        t=os.fstat(fd)
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size
        return b
    finally:os.close(fd)

def metadata(path):
 p=Path(path)
 for q in (p,*p.parents):assert not stat.S_ISLNK(q.lstat().st_mode)
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20) and s.st_nlink==1
 return {"device":s.st_dev,"inode":s.st_ino,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"bytes":s.st_size,"mtimeNS":s.st_mtime_ns,"ctimeNS":s.st_ctime_ns}
result={"outcome":"FAILED_OR_UNKNOWN","at":now(),"automaticRetry":False,"automaticSuccessor":False,"ASCGETOnly":True,"physicalClosureRequired":True}
p=None;stopped=False;start=time.monotonic();buffers=[bytearray(),bytearray()];decoded={};adsha=None;phase_stage="pre-entry qualification"
try:
 sourceBefore=read_raw(PLAN["originalObserverPath"],65536)
 assert hashlib.sha256(sourceBefore).hexdigest()==PLAN["originalObserverSHA256"]
 loaderBefore=metadata(PLAN["environmentLoader"])
 pre=PLAN["callerContract"]["prefix"]
 assert pre==["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1"]
 assert md(pre+["/bin/launchctl","managername"]).strip()=="Aqua"
 assert md(pre+["/usr/bin/id","-u"]).strip()=="501" and md(pre+["/usr/bin/id","-g"]).strip()=="20"
 pressure=int(md(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
 total=int(md(["/usr/sbin/sysctl","-n","hw.memsize"]))
 report=md(["/usr/bin/memory_pressure","-Q"]);match=re.search(r"free percentage:\s*(\d+)%",report);assert match
 available=total*int(match.group(1))//100;free=shutil.disk_usage("/System/Volumes/Data").free
 needDisk=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]+PLAN["ownNEWBytes"];needRAM=PLAN["osRAMBytes"]+ad["peerAdditionalRAMBytes"]+PLAN["ownRAMBytes"]
 assert pressure==1 and free>=needDisk and available>=needRAM,{"free":free,"needDisk":needDisk,"freeRAM":available,"needRAM":needRAM,"pressure":pressure}
 rows=[]
 for line in md(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
  x=line.strip().split(None,4)
  if len(x)==5 and any(k in x[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(x)
 assert not rows,{"unexpectedProducerRows":rows}
 decoded={}
 assert set(OPAQUE)==set(PLAN["controls"])
 for name,row in OPAQUE.items():
  assert Path(name).name==name
  b=base64.b64decode(row["base64"],validate=True)
  assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==PLAN["controls"][name]
  decoded[name]=b
 assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"]) and active-time.time()>32
 for stage_dir in (R,Q,N):stage_dir.mkdir(mode=0o700);os.chown(stage_dir,501,20)
 for name,b in decoded.items():save(name,b);os.chmod(Q/name,0o644)
 adsha=save("ADMISSION.actual.json",(json.dumps(ad,ensure_ascii=False,indent=2)+"\n").encode())
 save("PLAN.actual.json",(json.dumps(PLAN,ensure_ascii=False,indent=2)+"\n").encode())
 assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<131072
 save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
 command=pre+["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/bin/zsh","-c","source /Users/m1/.config/apple-signing/env.sh && exec /usr/bin/python3 -B "+str(Q/"asc_ci_product_read.py")+" "+str(R)]
 persist("DIRECT-ADMISSION.json",{"at":now(),"providerIdentity":provider,"sourceControls":PLAN["controls"],"callerContract":PLAN["callerContract"],"command":command,"admissionSHA256":adsha,"environmentLoaderMetadataBefore":loaderBefore,"capacity":{"freeBytes":free,"requiredDiskBytes":needDisk,"availableRAMBytes":available,"requiredRAMBytes":needRAM,"pressure":pressure},"method":"GET","endpoint":PLAN["endpoint"],"getAttemptsMax":1,"writesMax":0,"GCPWrites":False})
 phase_stage="bounded caller transport or schema"
 assert remaining(40,work=True)>32
 p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(p)
 ident=m.process_identity(p.pid);assert ident and ident["pid"]==ident["pgid"]==p.pid and ident["ppid"]==os.getpid()
 persist("CALLER-LAUNCH.json",{"at":now(),"identity":ident,"command":command})
 print(json.dumps({"phase":"ASC_GET_CALLER_ENTRY","at":now(),"identity":ident,"ASCGETOnly":True}),flush=True)
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():0,p.stderr.fileno():1}
 while streams or p.poll() is None:
  allowance=remaining(.1,work=True)
  assert shutil.disk_usage("/System/Volumes/Data").free>=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]
  assert allocated()<=PLAN["ownNEWBytes"]
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fileno in rd:
   b=os.read(fileno,16384)
   if b:
    assert sum(map(len,buffers))+len(b)<=65536,"Complete withheld caller output cap"
    buffers[streams[fileno]].extend(b)
   else:del streams[fileno]
 a,b=map(bytes,buffers)
 result["callerOutput"]={"stdoutBytes":len(a),"stdoutSHA256":hashlib.sha256(a).hexdigest(),"stderrBytes":len(b),"stderrSHA256":hashlib.sha256(b).hexdigest(),"rawOutputPublished":False}
 raw=read_raw(N/"RESULT.json",65536);caller=json.loads(raw)
 terminal=json.loads(a)
 assert not b and terminal["phase"]=="ASC_READ_TERMINAL" and terminal["result"]==caller and terminal["resultSHA256"]==hashlib.sha256(raw).hexdigest()
 result.update(outcome="CALLER_TERMINAL",callerOutcome=caller["outcome"],callerResultSHA256=hashlib.sha256(raw).hexdigest(),entryDirectChildExitCode=p.returncode)
except BaseException as exc:result.update(errorType=type(exc).__name__,errorStage=phase_stage,callerOutcomeUncertain=p is not None,getCallerDispatched=p is not None)
finally:
 if p is not None and p.poll() is None:stopped=True;stop_local(p)
 for probe in probes:
  if probe.poll() is None:stop_local(probe)
 result.update(at=now(),elapsedSeconds=time.monotonic()-start,entryDirectChildExitCode=p.poll() if p is not None else None,entryWasStopped=stopped,getCallerDispatched=p is not None,recordedProbeCount=len(probe_rows),recordedProbesTerminal=all(q.poll() is not None for q in probes),runRootExistsAtTerminal=os.path.lexists(R))
 try:persist("TRANSPORT-RESULT.json",result,terminal=True)
 except BaseException as exc:
  result["transportPersistenceError"]=type(exc).__name__
  print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","errorType":type(exc).__name__,"transport":result,"providerIdentity":provider}),flush=True)
# Automatic independent closure; it cannot be skipped by a transport persistence error.
try:
 assert p is not None and p.poll() is not None
 raw=read_raw(N/"RESULT.json",65536)
 request={"deadlineEpoch":end-2,"entryPID":p.pid,"entryPGID":p.pid,"entryTerminalObserved":True,"entryDirectChildExitCode":p.returncode,"entryWasStopped":stopped,"admissionSHA256":adsha,"resultSHA256":hashlib.sha256(raw).hexdigest()}
 physical=decoded["ASC-PHYSICAL.template.py"].decode()
 replacements={"REQUEST=ROOT_FILL_ASC_PHYSICAL_REQUEST":"REQUEST="+repr(request),"PLAN=ROOT_FILL_ASC_PLAN":"PLAN="+repr(PLAN)}
 for key,value in replacements.items():
  assert physical.splitlines().count(key)==1;physical=physical.replace("\n"+key+"\n","\n"+value+"\n")
 allowance=end-time.time()-2;assert allowance>6
 cp=subprocess.Popen(ownedargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:
  persist("PHYSICAL-LAUNCH.json",{"at":now(),"pid":cp.pid,"pgid":cp.pid})
  a,b=cp.communicate(timeout=allowance)
 except BaseException:stop_local(cp);raise
 assert len(a)<=131072 and len(b)<=65536 and not b
 j=json.loads(a);assert j["phase"]=="PHYSICAL_TERMINAL"
 rawp=base64.b64decode(j.pop("rawPhysicalBase64"),validate=True);rawr=base64.b64decode(j.pop("rawResultBase64"),validate=True)
 assert hashlib.sha256(rawp).hexdigest()==j["sha256"] and hashlib.sha256(rawr).hexdigest()==j["resultSHA256"]
 save("PHYSICAL-CLOSURE.mac-raw.json",rawp);save("RESULT.mac-raw.json",rawr)
 mac_closure={"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
 assert cp.returncode==0 and j["outcome"]=="FULL_PHYSICAL_RETURN"
except BaseException as exc:mac_closure.update(outcome="HANDOFF_REQUIRED",errorType=type(exc).__name__)
# A missing namespace/result cannot bypass an independent known-scope attempt.
if mac_closure.get("externalReadNaturalExit")!=0 or mac_closure.get("receipt",{}).get("outcome")!="FULL_PHYSICAL_RETURN":
 try:
  assert all(q.poll() is not None for q in procs+probes)
  request={"pids":[q.pid for q in procs+probes],"pgids":[q.pid for q in procs+probes],"deadlineEpoch":end-2,"metadataPSCapBytes":PLAN["metadataPSCapBytes"],"sampleIntervalSeconds":5}
  code="\"\"\"Independent known process/group return only; never ASC or import payload acceptance.\"\"\"\nimport os,sys,json,time,datetime,subprocess\nassert os.getuid()==0\nrequest=REQUEST\nknown=set(request[\"pids\"]);groups=set(request[\"pgids\"]);checks=[]\nfor i in range(2):\n left=request[\"deadlineEpoch\"]-time.time();assert left>0\n p=subprocess.run([\"/bin/ps\",\"-axo\",\"pid=,pgid=\"],capture_output=True,text=True,timeout=min(4,left))\n assert p.returncode==0 and len(p.stdout.encode())+len(p.stderr.encode())<=request[\"metadataPSCapBytes\"]\n rows=[]\n for line in p.stdout.splitlines():\n  fields=line.split();assert len(fields)==2 and all(x.isdigit() for x in fields)\n  pid,pg=map(int,fields)\n  if pid in known or pg in groups:rows.append({\"pid\":pid,\"pgid\":pg})\n checks.append({\"atUTC\":datetime.datetime.now(datetime.timezone.utc).isoformat(),\"remainingRecordedOwnedRows\":rows})\n if not i:\n  assert request[\"deadlineEpoch\"]-time.time()>request[\"sampleIntervalSeconds\"]\n  time.sleep(request[\"sampleIntervalSeconds\"])\nfull=all(not x[\"remainingRecordedOwnedRows\"] for x in checks) and time.time()<request[\"deadlineEpoch\"]\nrecord={\"schema\":\"NotebookPreEntryKnownScopeReturn.v1\",\"outcome\":\"FULL_KNOWN_SCOPE_RETURN\" if full else \"HANDOFF_REQUIRED\",\"pids\":sorted(known),\"pgids\":sorted(groups),\"checks\":checks,\"payloadAcceptance\":False,\"unknownOwnershipExcludedFromClaim\":True,\"deadlineEpoch\":request[\"deadlineEpoch\"]}\nprint(json.dumps(record,sort_keys=True),flush=True)\nsys.exit(0 if full else 1)\n".replace("request=REQUEST","request="+repr(request))
  allowance=end-time.time()-2;assert allowance>6
  cp=subprocess.Popen(ownedargv(code),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
  print(json.dumps({"phase":"PREENTRY_PHYSICAL_ENTRY","at":now(),"pid":cp.pid,"pgid":cp.pid,"knownPIDs":request["pids"],"knownPGIDs":request["pgids"]}),flush=True)
  try:a,b=cp.communicate(timeout=allowance)
  except BaseException:stop_local(cp);raise
  assert len(a)<=32768 and len(b)<=32768 and not b
  rr=json.loads(a);assert rr["outcome"]=="FULL_KNOWN_SCOPE_RETURN" and rr["payloadAcceptance"] is False and cp.returncode==0
  early_closure={"naturalExit":cp.returncode,"observerPID":cp.pid,"observerPGID":cp.pid,"sha256":hashlib.sha256(a).hexdigest(),"rawBase64":base64.b64encode(a).decode(),"record":rr}
  print(json.dumps({"phase":"PREENTRY_PHYSICAL_TERMINAL","closure":early_closure}),flush=True)
 except BaseException as exc:early_closure={"outcome":"HANDOFF_REQUIRED","errorType":type(exc).__name__}
known={x.pid for x in procs+probes}

try:
 for iteration in range(2):
  q=md(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],t=remaining(1),work=False);rows=[]
  for line in q.splitlines():
   f=line.split(None,3)
   if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
  local.append({"at":now(),"available":True,"remainingRecordedOwnedRows":rows})
  if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"errorType":type(exc).__name__})
normal_physical=mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "errorType" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
full=(normal_physical or early_closure.get("naturalExit")==0) and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and all(q.poll() is not None for q in probes) and time.time()<=end
physical={"at":now(),"outcome":("FULL_RECORDED_CHILD_RETURN" if normal_physical else "FULL_KNOWN_SCOPE_WITHOUT_PAYLOAD") if full else "HANDOFF_REQUIRED","remote":mac_closure,"preEntryKnownScope":early_closure,"recordedMetadataProbes":probe_rows,"payloadPhysicalQualified":normal_physical,"directKnownChildObservations":local,"providerIdentity":provider,"directProviderNaturalTerminalRequired":True,"withinOriginalWholeDeadline":time.time()<=end,"automaticSuccessor":False,"retainedBytesNotFreed":True}
physical_persisted=False
try:
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss<=PLAN["ownRAMBytes"]
 physical["allocatedBytesBeforeFinalReceipt"]=allocated()
 physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True);physical_persisted=True
except BaseException as exc:
 physical_sha=None
 raw=(json.dumps(physical,indent=2,sort_keys=True)+"\n").encode();assert len(raw)<=32768
 print(json.dumps({"phase":"PHYSICAL_PROVIDER_STDOUT_ONLY","errorType":type(exc).__name__,"sha256":hashlib.sha256(raw).hexdigest(),"rawPhysicalBase64":base64.b64encode(raw).decode(),"resourceScopeClosed":full,"payloadAcceptance":False}),flush=True)
caller=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
completed=full and normal_physical and physical_persisted and p is not None and p.returncode==0 and not stopped and result.get("outcome")=="CALLER_TERMINAL" and "transportPersistenceError" not in result and caller.get("completedRead") is True
print(json.dumps({"phase":"DIRECT_PROVIDER_TERMINAL","at":now(),"providerIdentity":provider,"status":"COMPLETED_ASC_CIPRODUCT_READ" if completed else ("REFUSED_BEFORE_CALLER_WITH_KNOWN_SCOPE_RETURN" if full and p is None else "FAILED_OR_HANDOFF_REQUIRED"),"qualificationOutcome":caller.get("outcome"),"httpStatus":caller.get("httpStatus"),"errorCodes":caller.get("errorCodes"),"productID":caller.get("productID") if completed else None,"productAccessible":bool(completed and caller.get("productAccessible")),"physical":physical,"physicalSHA256":physical_sha,"physicalPersistedOnMac":physical_persisted,"resourceScopeClosed":full,"GETCallerDispatched":p is not None,"evidence":str(R),"workerResultPath":str(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"workerResultSHA256":sha(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"macPhysicalPath":str(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"macPhysicalSHA256":sha(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"credentialsPrinted":False,"GCPWrites":False,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if completed else 1)
