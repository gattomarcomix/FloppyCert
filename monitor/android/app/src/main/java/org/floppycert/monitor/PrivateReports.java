package org.floppycert.monitor;
import java.net.URL;
import java.io.*;
import java.nio.charset.StandardCharsets;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
import android.util.Base64;
final class PrivateReports {
 private static final String BASE="https://api.github.com/repos/gattomarcomix/FloppyChat/";
 static final class AccessException extends IOException { final int status; AccessException(int s){super("GitHub HTTP "+s);status=s;} }
 static String get(String path,String token)throws Exception{
  if(Thread.currentThread().isInterrupted())throw new InterruptedException();
  HttpsURLConnection c=(HttpsURLConnection)new URL(BASE+path).openConnection();
  try{c.setInstanceFollowRedirects(false);c.setConnectTimeout(15000);c.setReadTimeout(15000);c.setRequestProperty("Authorization","Bearer "+token);c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("X-GitHub-Api-Version","2022-11-28");
   int status=c.getResponseCode();if(status!=200)throw new AccessException(status);
   try(InputStream in=c.getInputStream()){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){if(Thread.currentThread().isInterrupted())throw new InterruptedException();if(out.size()+n>1500000)throw new IOException("Report troppo grande");out.write(b,0,n);}return out.toString("UTF-8");}
  }finally{c.disconnect();}
 }
 static String latest(String stream,String token)throws Exception{
  if(!stream.matches("LINE-[0-7]|PLAN-001-[A-D]|PLAN-002-[A-C]"))throw new IOException("Gruppo non valido");
  get("",token);
  String dir="outbox/"+stream+"/";
  JSONArray commits=new JSONArray(get("commits?sha=main&path="+dir+"&per_page=1",token));
  if(commits.length()==0)return "Nessun report trovato";
  JSONObject commit=commits.getJSONObject(0);String sha=commit.getString("sha");
  if(!sha.matches("[0-9a-f]{40}"))throw new IOException("SHA non valido");
  JSONArray files=new JSONObject(get("commits/"+sha,token)).getJSONArray("files");
  StringBuilder out=new StringBuilder("Ultimo aggiornamento: "+commit.getJSONObject("commit").getJSONObject("committer").getString("date")+"\n");
  int count=0;
  for(int i=0;i<files.length()&&count<5;i++){
   JSONObject file=files.getJSONObject(i);String name=file.getString("filename");
   if(!name.startsWith(dir)||!name.matches("[A-Za-z0-9_./-]+")||name.contains("..")||!(name.endsWith(".json")||name.endsWith(".md")||name.endsWith(".txt"))||"removed".equals(file.optString("status")))continue;
   JSONObject data=new JSONObject(get("contents/"+name+"?ref="+sha,token));
   if(!"base64".equals(data.optString("encoding"))||!"file".equals(data.optString("type"))||data.optLong("size",Long.MAX_VALUE)>262144)continue;
   String body=new String(Base64.decode(data.getString("content"),Base64.DEFAULT),StandardCharsets.UTF_8);
   out.append("\n").append(name).append("\n").append(body).append("\n");count++;
  }
  if(count==0)out.append("\nNessun documento leggibile nell'ultimo aggiornamento.");
  return out.toString();
 }
}
