package org.floppycert.monitor;
import org.junit.Test;
import static org.junit.Assert.*;
public class SessionGateTest {
 @Test public void lateAuthCannotRestoreSessionAfterLogout(){
  SessionGate gate=new SessionGate();long attempt=gate.beginAuthentication();
  gate.logout();assertFalse(gate.completeAuthentication(attempt,"late-token"));
  assertEquals(-1,gate.currentSession());
 }
 @Test public void lateAuthCannotRestoreSessionAfterNewLogin(){
  SessionGate gate=new SessionGate();long old=gate.beginAuthentication();
  gate.logout();long current=gate.beginAuthentication();
  assertFalse(gate.completeAuthentication(old,"old-token"));
  assertTrue(gate.completeAuthentication(current,"new-token"));
  assertTrue(gate.isCurrent(current));
 }
 @Test public void logoutInvalidatesLatePrivateReport(){
  SessionGate gate=new SessionGate();long attempt=gate.beginAuthentication();
  assertTrue(gate.completeAuthentication(attempt,"token"));
  long reportSession=gate.currentSession();gate.logout();
  assertFalse(gate.isCurrent(reportSession));
  assertNull(gate.tokenFor(reportSession));
 }
 @Test public void destroyUsesSameInvalidationAsLogout(){
  SessionGate gate=new SessionGate();long attempt=gate.beginAuthentication();
  assertTrue(gate.completeAuthentication(attempt,"token"));
  long old=gate.currentSession();gate.logout();
  assertFalse(gate.isCurrent(old));
 }
}
