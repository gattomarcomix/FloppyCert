package org.floppycert.monitor;
final class RefreshPair {
 private long epoch;
 private boolean pending;
 private String chat,commits;
 boolean pending(){return pending;}
 void begin(long value){abort();epoch=value;pending=true;}
 void abort(){pending=false;chat=null;commits=null;}
 String[] accept(long value,boolean isChat,String label){
  if(!pending||epoch!=value)return null;
  if(isChat)chat=label;else commits=label;
  if(chat==null||commits==null)return null;
  String[] result={chat,commits};abort();return result;
 }
}
