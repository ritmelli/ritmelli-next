# What users may do with a task, from the ACL Windows enforces: as in v0.7.0's check, nothing that writes,
# deletes or changes the ACL, and run it. tasks.ps1 and machine_setup.ps1 dot-source it.
function Users($sddl) {
  $write = 0x2 -bor 0x4 -bor 0x10 -bor 0x100 -bor 0x10000 -bor 0x40000 -bor 0x80000 -bor 0x10000000 -bor 0x40000000
  $run = $false
  foreach ($ace in (New-Object Security.AccessControl.RawSecurityDescriptor $sddl).DiscretionaryAcl) {
    if ($ace.AceType -ne 'AccessAllowed' -or $ace.SecurityIdentifier.Value -notin 'S-1-5-11', 'S-1-5-32-545', 'S-1-1-0', 'S-1-5-4') { continue }
    if ($ace.AccessMask -band $write) { return 'write' }
    if ($ace.AccessMask -band (0x20000000 -bor 0x20)) { $run = $true }
  }
  if ($run) { 'read and run' } else { 'read' }
}
