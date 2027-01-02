package org.floppycert.monitor;
/** Serializes authentication completion, logout and private-report delivery. */
final class SessionGate {
 private long generation=0;
 private String token;
 synchronized long beginAuthentication(){token=null;return ++generation;}
 synchronized boolean completeAuthentication(long attempt,String value){
  if(attempt!=generation||value==null||value.isEmpty())return false;
  token=value;return true;
 }
 synchronized long currentSession(){return token==null?-1:generation;}
 synchronized String tokenFor(long session){return session==generation?token:null;}
 synchronized boolean isCurrent(long session){return token!=null&&session==generation;}
 synchronized void logout(){generation++;token=null;}
}
