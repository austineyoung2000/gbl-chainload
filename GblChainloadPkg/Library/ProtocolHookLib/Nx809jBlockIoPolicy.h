/* NX809J experimental OEM-partition compatibility policy.
 * Does not change any BlockIo operation, secure-service hook, or profile.
 * A reserve partition reported by firmware must still be hooked.
 */
#ifndef NX809J_BLOCK_IO_POLICY_H
#define NX809J_BLOCK_IO_POLICY_H
#ifndef GBL_NX809J_EXPERIMENTAL
#define GBL_NX809J_EXPERIMENTAL 0
#endif
static inline int GblAllowAbsentReserve(int experimental, unsigned long long reserve_seen)
{
  return experimental && reserve_seen == 0;
}
static inline int GblBlockIoComplete(int experimental, unsigned long long installed,
                                    unsigned long long efisp_installed)
{
  return installed != 0 && (!experimental || efisp_installed != 0);
}
#endif
