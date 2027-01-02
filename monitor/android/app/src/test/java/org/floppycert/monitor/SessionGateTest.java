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
 @Test public void queuedProviderCompletionAfterLogoutIsRejected(){
  SessionGate gate=new SessionGate();long attempt=gate.beginAuthentication();
  java.util.ArrayDeque<Runnable> ui=new java.util.ArrayDeque<>();
  java.util.concurrent.atomic.AtomicBoolean persisted=new java.util.concurrent.atomic.AtomicBoolean();
  ui.add(()->{if(gate.completeAuthentication(attempt,"simulated-provider-token"))persisted.set(true);});
  gate.logout();ui.remove().run();
  assertFalse(persisted.get());assertEquals(-1,gate.currentSession());
 }
 @Test public void queuedReportCannotRenderAfterAccountSwitch(){
  SessionGate gate=new SessionGate();long old=gate.beginAuthentication();
  assertTrue(gate.completeAuthentication(old,"old"));
  java.util.ArrayDeque<Runnable> ui=new java.util.ArrayDeque<>();
  java.util.List<String> rendered=new java.util.ArrayList<>();
  ui.add(()->{if(gate.isCurrent(old))rendered.add("old-private-report");});
  gate.logout();long current=gate.beginAuthentication();
  assertTrue(gate.completeAuthentication(current,"new"));
  ui.add(()->{if(gate.isCurrent(current))rendered.add("new-private-report");});
  ui.removeLast().run();ui.removeFirst().run();
  assertEquals(java.util.Collections.singletonList("new-private-report"),rendered);
 }
 @Test public void queuedProviderCompletionCannotReplaceNewSession(){
  SessionGate gate=new SessionGate();long old=gate.beginAuthentication();
  java.util.ArrayDeque<Runnable> ui=new java.util.ArrayDeque<>();
  ui.add(()->assertFalse(gate.completeAuthentication(old,"obsolete")));
  gate.logout();long current=gate.beginAuthentication();
  assertTrue(gate.completeAuthentication(current,"current"));
  ui.remove().run();assertEquals("current",gate.tokenFor(current));
  assertNull(gate.tokenFor(old));
 }
 @Test public void newAuthenticationCannotRelabelOldCredential(){
  SessionGate gate=new SessionGate();long old=gate.beginAuthentication();
  assertTrue(gate.completeAuthentication(old,"old"));
  long next=gate.beginAuthentication();
  assertEquals(-1,gate.currentSession());
  assertNull(gate.tokenFor(next));assertFalse(gate.isCurrent(old));
  assertTrue(gate.completeAuthentication(next,"new"));
  assertEquals("new",gate.tokenFor(next));
 }
}
