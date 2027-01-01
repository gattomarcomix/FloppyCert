package org.floppycert.monitor;
import java.net.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONObject;

final class DeviceAuth {
 static final class Challenge {
  final String deviceCode,userCode; final int interval; final long deadline;
  Challenge(JSONObject j)throws Exception {
   deviceCode=j.getString("device_code");userCode=j.getString("user_code");
   if(!"https://github.com/login/device".equals(j.getString("verification_uri")))throw new IOException("Unexpected verification URL");
   interval=Math.max(5,j.optInt("interval",5));
   int expires=j.getInt("expires_in");if(expires<=0||expires>3600)throw new IOException("Invalid expiry");
   deadline=android.os.SystemClock.elapsedRealtime()+expires*1000L;
  }
 }
 static String enc(String s)throws Exception{return URLEncoder.encode(s,"UTF-8");}
 static JSONObject post(String endpoint,String body)throws Exception {
  HttpsURLConnection c=(HttpsURLConnection)new URL("https://github.com/login/"+endpoint).openConnection();
  try{c.setInstanceFollowRedirects(false);c.setConnectTimeout(15000);c.setReadTimeout(15000);
   c.setRequestMethod("POST");c.setDoOutput(true);c.setRequestProperty("Accept","application/json");c.setRequestProperty("Content-Type","application/x-www-form-urlencoded");
   try(OutputStream o=c.getOutputStream()){o.write(body.getBytes(StandardCharsets.UTF_8));}
   if(c.getResponseCode()!=200)throw new IOException("Authorization service unavailable");
   try(InputStream in=c.getInputStream()){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){if(out.size()+n>65536)throw new IOException("Response too large");out.write(b,0,n);}return new JSONObject(out.toString("UTF-8"));}
  }finally{c.disconnect();}
 }
 static Challenge begin(String clientId)throws Exception {
  if(!clientId.matches("[A-Za-z0-9_]{8,100}"))throw new IOException("GitHub App client ID missing or invalid");
  return new Challenge(post("device/code","client_id="+enc(clientId)));
 }
 static String await(String clientId,Challenge challenge)throws Exception {
  int interval=challenge.interval;
  while(android.os.SystemClock.elapsedRealtime()<challenge.deadline){
   Thread.sleep(interval*1000L);
   if(android.os.SystemClock.elapsedRealtime()>=challenge.deadline)break;
   JSONObject j=post("oauth/access_token","client_id="+enc(clientId)+"&device_code="+enc(challenge.deviceCode)+"&grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Adevice_code");
   if(j.has("access_token")&&"bearer".equalsIgnoreCase(j.optString("token_type"))){String token=j.getString("access_token");if(token.isEmpty())throw new IOException("Empty token");return token;}
   switch(j.optString("error")){case "authorization_pending":break;case "slow_down":interval+=5;break;case "access_denied":throw new IOException("Accesso negato");case "expired_token":throw new IOException("Codice scaduto");default:throw new IOException("Autorizzazione non riuscita");}
  }throw new IOException("Codice scaduto");
 }
}
