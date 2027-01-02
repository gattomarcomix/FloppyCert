package org.floppycert.monitor;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.net.Uri;
import android.content.Intent;
import android.widget.*;
public class MainActivity extends Activity {
 private static final String HOME="https://gattomarcomix.github.io/FloppyCert/monitor/";
 private TextView privateStatsView,chatStatsView; private WebView web; private TextView connection; private android.app.AlertDialog privateDialog; private long uiAttempt;
 private Thread authThread,reportThread; private final SessionGate sessions=new SessionGate(); private volatile boolean destroyed;
 @Override public void onCreate(Bundle b){super.onCreate(b);getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);restoreSession();
 LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setBackgroundColor(0xff0b1220);
 LinearLayout bar=new LinearLayout(this);bar.setGravity(android.view.Gravity.CENTER_VERTICAL);bar.setPadding(dp(16),dp(8),dp(8),dp(8));root.addView(bar);
 LinearLayout labels=new LinearLayout(this);labels.setOrientation(1);bar.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
 TextView title=new TextView(this);title.setText("FloppyMonitor");title.setTextColor(0xffeaf1fa);title.setTextSize(20);title.setTypeface(null,android.graphics.Typeface.BOLD);labels.addView(title);
 connection=new TextView(this);connection.setTextSize(12);labels.addView(connection);updateConnection();verifyIdentity();
 ImageButton reload=actionIcon(android.R.drawable.ic_popup_sync,"Aggiorna dashboard");bar.addView(reload);
 ImageButton login=actionIcon(android.R.drawable.ic_lock_lock,"Accesso e report privati GitHub");bar.addView(login);login.setOnClickListener(v->login()); ImageButton settings=actionIcon(android.R.drawable.ic_menu_preferences,"Configurazione accesso GitHub");bar.addView(settings);settings.setOnClickListener(v->configureAccess());
 if(BuildConfig.PROVISIONAL_SIGNING){TextView warning=new TextView(this);warning.setText("Versione provvisoria: firma persistente non disponibile. Un futuro aggiornamento potrebbe richiedere la reinstallazione.");warning.setTextColor(0xffffd084);warning.setBackgroundColor(0xff352a18);warning.setPadding(dp(16),dp(10),dp(16),dp(10));root.addView(warning);}
 web=new WebView(this);root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
 WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
 web.setWebViewClient(new WebViewClient(){@Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest req){Uri u=req.getUrl();if("https".equals(u.getScheme())&&"gattomarcomix.github.io".equals(u.getHost())&&u.getPath()!=null&&u.getPath().startsWith("/FloppyCert/monitor/"))return false;if("https".equals(u.getScheme()))try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(android.content.ActivityNotFoundException ignored){}return true;}});
 reload.setOnClickListener(v->refreshDashboard());web.loadUrl(HOME);
 TextView privateSummary=new TextView(this);privateStatsView=privateSummary;privateSummary.setText("Statistiche private · tocca per aggiornare");privateSummary.setTextColor(0xffb9d8ff);privateSummary.setPadding(dp(16),dp(10),dp(16),dp(10));root.addView(privateSummary,1);privateSummary.setOnClickListener(v->{if(!snapshot.pending())privateStatistics(privateSummary);});
 chatStatsView=new TextView(this);chatStatsView.setText("Attività chat · tocca per verificare");chatStatsView.setTextColor(0xffb9d8ff);chatStatsView.setPadding(dp(16),dp(10),dp(16),dp(10));root.addView(chatStatsView,2);chatStatsView.setOnClickListener(v->chatStatistics());
 }

 private static final String KEY_ALIAS="floppymonitor.session.v1";
 private android.content.SharedPreferences vault(){return getSharedPreferences("session_vault",MODE_PRIVATE);}
 private javax.crypto.SecretKey vaultKey(boolean create) throws Exception {
  java.security.KeyStore ks=java.security.KeyStore.getInstance("AndroidKeyStore");ks.load(null);
  if(!ks.containsAlias(KEY_ALIAS)){if(!create)throw new java.security.KeyStoreException("Missing vault key");javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");gen.init(new android.security.keystore.KeyGenParameterSpec.Builder(KEY_ALIAS,android.security.keystore.KeyProperties.PURPOSE_ENCRYPT|android.security.keystore.KeyProperties.PURPOSE_DECRYPT).setBlockModes("GCM").setEncryptionPaddings("NoPadding").setKeySize(256).build());gen.generateKey();}
  return (javax.crypto.SecretKey)ks.getKey(KEY_ALIAS,null);
 }
 private boolean rememberSession(String token){return rememberCredential("chat",token);}
 private boolean rememberCredential(String slot,String token){
  try{javax.crypto.Cipher cipher=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");cipher.init(javax.crypto.Cipher.ENCRYPT_MODE,vaultKey(true));String iv=android.util.Base64.encodeToString(cipher.getIV(),android.util.Base64.NO_WRAP);String data=android.util.Base64.encodeToString(cipher.doFinal(token.getBytes(java.nio.charset.StandardCharsets.UTF_8)),android.util.Base64.NO_WRAP);android.content.SharedPreferences.Editor edit=vault().edit().putString(slot+".iv",iv).putString(slot+".data",data);if(slot.equals("chat"))edit.remove("iv").remove("data");if(!edit.commit())throw new java.io.IOException();return true;}catch(Exception e){android.content.SharedPreferences.Editor cleanup=vault().edit().remove(slot+".iv").remove(slot+".data");if(slot.equals("chat"))cleanup.remove("iv").remove("data");boolean removed=cleanup.commit();Toast.makeText(this,removed?"Salvataggio cifrato non riuscito":"Errore archivio credenziali: rimozione non confermata",Toast.LENGTH_LONG).show();return false;}
 }
 private String readCredential(String slot){
  try{String iv=vault().getString(slot+".iv",null),data=vault().getString(slot+".data",null);if(slot.equals("chat")&&iv==null&&data==null){iv=vault().getString("iv",null);data=vault().getString("data",null);}if(iv==null||data==null)return null;javax.crypto.Cipher cipher=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");cipher.init(javax.crypto.Cipher.DECRYPT_MODE,vaultKey(false),new javax.crypto.spec.GCMParameterSpec(128,android.util.Base64.decode(iv,android.util.Base64.NO_WRAP)));return new String(cipher.doFinal(android.util.Base64.decode(data,android.util.Base64.NO_WRAP)),java.nio.charset.StandardCharsets.UTF_8);}catch(Exception e){return null;}
 }
 private void restoreSession(){String token=readCredential("chat");if(token!=null)sessions.completeAuthentication(sessions.beginAuthentication(),token);}
 private void forgetSession(){vault().edit().clear().commit();try{java.security.KeyStore ks=java.security.KeyStore.getInstance("AndroidKeyStore");ks.load(null);ks.deleteEntry(KEY_ALIAS);}catch(Exception ignored){}}
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 private ImageButton actionIcon(int icon,String description){ImageButton b=new ImageButton(this);b.setImageResource(icon);b.setColorFilter(0xffb9d8ff);b.setContentDescription(description);b.setTooltipText(description);android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();bg.setColor(0xff20334b);bg.setCornerRadius(dp(12));b.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(0x4479baff),bg,null));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(48),dp(48));lp.setMargins(dp(6),0,0,0);b.setLayoutParams(lp);b.setPadding(dp(12),dp(12),dp(12),dp(12));return b;}
 private void updateConnection(){if(connection!=null){boolean active=sessions.currentSession()>=0;connection.setText(active?(accountLogin==null?"GitHub · sessione da verificare":"GitHub · @"+accountLogin):"GitHub · non connesso");connection.setTextColor(active?0xff79e5bb:0xffffd084);}}
 private android.app.AlertDialog settingsDialog, authDialog;
 private String accountLogin,accountName;
 private android.graphics.Bitmap accountAvatar;
 private android.graphics.Bitmap loadAvatar(String address,long session){
  try{java.net.URL url=new java.net.URL(address);if(!"https".equals(url.getProtocol())||!"avatars.githubusercontent.com".equals(url.getHost())||url.getUserInfo()!=null||(url.getPort()!=-1&&url.getPort()!=443)||!sessions.isCurrent(session))return null;
   javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)url.openConnection();try{c.setInstanceFollowRedirects(false);c.setConnectTimeout(5000);c.setReadTimeout(5000);if(c.getResponseCode()!=200)return null;java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();try(java.io.InputStream in=c.getInputStream()){byte[] buf=new byte[4096];int n;while((n=in.read(buf))!=-1){if(out.size()+n>524288)return null;out.write(buf,0,n);}}byte[] bytes=out.toByteArray();android.graphics.BitmapFactory.Options o=new android.graphics.BitmapFactory.Options();o.inJustDecodeBounds=true;android.graphics.BitmapFactory.decodeByteArray(bytes,0,bytes.length,o);if(o.outWidth<1||o.outHeight<1||o.outWidth>4096||o.outHeight>4096)return null;o.inJustDecodeBounds=false;o.inSampleSize=1;while(Math.max(o.outWidth,o.outHeight)/o.inSampleSize>256)o.inSampleSize*=2;return android.graphics.BitmapFactory.decodeByteArray(bytes,0,bytes.length,o);}finally{c.disconnect();}
  }catch(Exception ignored){return null;}
 }
 private long identitySession=-1;
 private boolean identityRunning;
 private void verifyIdentity(){
  final long session=sessions.currentSession();final String token=sessions.tokenFor(session);
  if(token==null||identityRunning)return;
  identityRunning=true;identitySession=session;
  new Thread(()->{
   String login=null,name=null,avatarUrl=null;int status=0;
   try{
    javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL("https://api.github.com/user").openConnection();
    try{c.setInstanceFollowRedirects(false);c.setConnectTimeout(10000);c.setReadTimeout(10000);c.setRequestProperty("Authorization","Bearer "+token);c.setRequestProperty("Accept","application/vnd.github+json");
     status=c.getResponseCode();if(status==200){java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();try(java.io.InputStream in=c.getInputStream()){byte[] buf=new byte[4096];int n;while((n=in.read(buf))!=-1){if(out.size()+n>65536)throw new java.io.IOException();out.write(buf,0,n);}}org.json.JSONObject profile=new org.json.JSONObject(out.toString("UTF-8"));String value=profile.optString("login");if(value.matches("[A-Za-z0-9-]{1,100}")){login=value;name=profile.optString("name","").trim();if(name.length()>120)name=name.substring(0,120);avatarUrl=profile.optString("avatar_url","");}}
    }finally{c.disconnect();}
   }catch(Exception ignored){}
   final int httpStatus=status;final String result=login,displayName=name;final android.graphics.Bitmap avatar=login==null?null:loadAvatar(avatarUrl,session);runOnUiThread(()->{if(destroyed||identitySession!=session||!sessions.isCurrent(session))return;identityRunning=false;if(httpStatus==401){cancelAuth();Toast.makeText(this,"Credenziale GitHub non più valida: accedi nuovamente",Toast.LENGTH_LONG).show();if(settingsDialog!=null&&settingsDialog.isShowing()){settingsDialog.dismiss();configureAccess();}return;}accountLogin=result;accountName=displayName;accountAvatar=avatar;updateConnection();if(settingsDialog!=null&&settingsDialog.isShowing()){settingsDialog.dismiss();configureAccess();}});
  }).start();
 }

 private void settingsRow(LinearLayout parent,int icon,String title,String subtitle,Runnable action){
  LinearLayout row=new LinearLayout(this);row.setGravity(android.view.Gravity.CENTER_VERTICAL);row.setPadding(dp(12),dp(10),dp(12),dp(10));
  android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();bg.setColor(0xff1c293b);bg.setCornerRadius(dp(12));row.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(0x4479baff),bg,null));
  LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.bottomMargin=dp(8);parent.addView(row,lp);row.setMinimumHeight(dp(64));
  ImageView image=new ImageView(this);image.setImageResource(icon);image.setColorFilter(0xff8bb8ff);row.addView(image,new LinearLayout.LayoutParams(dp(28),dp(28)));
  LinearLayout labels=new LinearLayout(this);labels.setOrientation(1);labels.setPadding(dp(14),0,dp(8),0);row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
  TextView heading=new TextView(this);heading.setText(title);heading.setTextColor(0xffeaf1fa);heading.setTextSize(16);heading.setTypeface(null,android.graphics.Typeface.BOLD);labels.addView(heading);
  TextView detail=new TextView(this);detail.setText(subtitle);detail.setTextColor(0xffb9c9df);detail.setTextSize(13);labels.addView(detail);
  TextView arrow=new TextView(this);arrow.setText("›");arrow.setTextColor(0xff8bb8ff);arrow.setTextSize(24);row.addView(arrow);
  row.setFocusable(true);row.setOnClickListener(v->{if(settingsDialog!=null)settingsDialog.dismiss();action.run();});
 }
 private void settingsSection(LinearLayout parent,String label){TextView text=new TextView(this);text.setText(label);text.setTextColor(0xff8bb8ff);text.setTextSize(12);text.setPadding(0,dp(12),0,dp(8));parent.addView(text);}
 private void configureAccess(){
  ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);LinearLayout panel=new LinearLayout(this);panel.setOrientation(1);panel.setPadding(dp(16),dp(8),dp(16),dp(16));panel.setBackgroundColor(0xff0b1220);scroll.addView(panel);
  settingsSection(panel,"ACCOUNT GITHUB");
  if(sessions.currentSession()>=0){settingsRow(panel,android.R.drawable.ic_menu_myplaces,accountLogin==null?"Identità non verificata":(accountName==null||accountName.isEmpty()?"@"+accountLogin:accountName+" · @"+accountLogin),identityRunning?"Verifica in corso":accountLogin==null?"Tocca per verificare l’identità GitHub":"Identità verificata · tocca per aggiornare",()->{verifyIdentity();configureAccess();});if(accountAvatar!=null){LinearLayout accountRow=(LinearLayout)panel.getChildAt(panel.getChildCount()-1);ImageView image=(ImageView)accountRow.getChildAt(0);image.clearColorFilter();image.setImageBitmap(accountAvatar);image.setScaleType(ImageView.ScaleType.CENTER_CROP);image.setLayoutParams(new LinearLayout.LayoutParams(dp(48),dp(48)));}}
  settingsRow(panel,android.R.drawable.ic_menu_myplaces,"Accedi a GitHub",BuildConfig.GITHUB_CLIENT_ID.isEmpty()?"Client ID non configurato nella build":sessions.currentSession()>=0?"Sessione presente · cambia account":"Browser ufficiale · password o provider disponibili",()->{
   if(BuildConfig.GITHUB_CLIENT_ID.isEmpty()){loginConfigurationMissing();return;}
   if(authThread!=null&&authThread.isAlive())return;
   invalidateMemory();vault().edit().remove("chat.iv").remove("chat.data").remove("iv").remove("data").commit();startAuth(BuildConfig.GITHUB_CLIENT_ID);
  });
  settingsSection(panel,"CREDENZIALI DEI REPOSITORY");
  settingsRow(panel,android.R.drawable.ic_dialog_email,"FloppyChat",readCredential("chat")!=null?"Credenziale presente · da verificare":"Configura token esistente",()->enterToken("chat"));
  settingsRow(panel,android.R.drawable.ic_lock_lock,"FloppyCert",readCredential("cert")!=null?"Credenziale presente · da verificare":"Configura token DISPATCH",()->enterToken("cert"));
  settingsRow(panel,android.R.drawable.ic_menu_manage,"FloppyC",readCredential("repo")!=null?"Credenziale presente · da verificare":"Configura token REPO",()->enterToken("repo"));
  settingsSection(panel,"SICUREZZA");
  settingsRow(panel,android.R.drawable.ic_menu_search,"Verifica accessi","Controlla la lettura dei repository",()->verifyAccess());
  settingsRow(panel,android.R.drawable.ic_menu_close_clear_cancel,"Disconnetti GitHub","Conserva i token FloppyCert e FloppyC",()->cancelAuth());
  settingsRow(panel,android.R.drawable.ic_menu_delete,"Cancella tutte le credenziali","Rimuove anche i token dei repository",()->new android.app.AlertDialog.Builder(this).setTitle("Cancella tutte le credenziali?").setNegativeButton("Annulla",null).setPositiveButton("Cancella",(d,w)->{invalidateMemory();forgetSession();}).show());
  settingsDialog=new android.app.AlertDialog.Builder(this,android.R.style.Theme_Material_Dialog_Alert).setTitle("Configurazione").setView(scroll).setNegativeButton("Chiudi",null).create();settingsDialog.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);settingsDialog.show();
 }
 private void loginConfigurationMissing(){new android.app.AlertDialog.Builder(this).setTitle("Accesso GitHub non configurato").setMessage("Questa build richiede il Client ID pubblico della GitHub App. Puoi usare un token esistente.").setPositiveButton("Chiudi",null).show();}
 private void enterToken(String slot){
  EditText field=new EditText(this);field.setSingleLine(true);field.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);field.setHint("Token GitHub");field.setImportantForAutofill(android.view.View.IMPORTANT_FOR_AUTOFILL_NO);
  android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setTitle("Token esistente").setMessage("Preferisci un token con sola lettura. Il token viene conservato cifrato sul dispositivo, mai inviato alla dashboard pubblica. L'app non effettua scritture.").setView(field).setNegativeButton("Annulla",null).setPositiveButton("Usa token",(d,w)->{String value=field.getText().toString().trim();field.setText("");if(value.isEmpty()||value.length()>512||!value.matches("[A-Za-z0-9_]+")){Toast.makeText(this,"Token non valido",Toast.LENGTH_LONG).show();return;}if(slot.equals("chat")){invalidateMemory();vault().edit().remove("iv").remove("data").commit();long attempt=sessions.beginAuthentication();sessions.completeAuthentication(attempt,value);updateConnection();}abortSnapshot();accessEpoch++;synchronized(commitCache){commitCache.clear();}if(privateStatsView!=null)privateStatsView.setText("Statistiche private · tocca per aggiornare");boolean saved=rememberCredential(slot,value);if(slot.equals("chat"))verifyIdentity();if(saved)Toast.makeText(this,"Credenziale salvata; accesso da verificare",Toast.LENGTH_LONG).show();}).create();
  dialog.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);dialog.show();
 }
 private static final class CommitSnapshot {
  final String head;final java.time.Instant since;final java.util.Map<String,java.time.Instant> dates;
  CommitSnapshot(String h,java.time.Instant s,java.util.Map<String,java.time.Instant> d){head=h;since=s;dates=d;}
 }
 private final java.util.Map<String,CommitSnapshot> commitCache=new java.util.HashMap<>();
 private static final class StatsPage {final org.json.JSONArray rows;final boolean more;StatsPage(org.json.JSONArray r,boolean m){rows=r;more=m;}}
 private StatsPage statsGet(String path,String token)throws Exception{
  javax.net.ssl.HttpsURLConnection conn=(javax.net.ssl.HttpsURLConnection)new java.net.URL("https://api.github.com/repos/gattomarcomix/FloppyC/"+path).openConnection();
  try{conn.setInstanceFollowRedirects(false);conn.setConnectTimeout(10000);conn.setReadTimeout(10000);conn.setRequestProperty("Authorization","Bearer "+token);conn.setRequestProperty("Accept","application/vnd.github+json");if(conn.getResponseCode()!=200)throw new java.io.IOException();
   java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();try(java.io.InputStream in=conn.getInputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){if(Thread.currentThread().isInterrupted())throw new InterruptedException();if(out.size()+n>4000000)throw new java.io.IOException();out.write(b,0,n);}}
   String link=conn.getHeaderField("Link");return new StatsPage(new org.json.JSONArray(out.toString("UTF-8")),link!=null&&link.contains("rel=\"next\""));
  }finally{conn.disconnect();}
 }
 private String declaredBlock(String group,String sha,String token)throws Exception{
  if(!sha.matches("[0-9a-f]{40}"))return null;
  org.json.JSONArray files=new org.json.JSONObject(PrivateReports.get("commits/"+sha,token)).getJSONArray("files");
  String prefix="outbox/"+group+"/";int inspected=0;boolean incomplete=false;String found=null;
  for(int i=0;i<files.length();i++){
   org.json.JSONObject file=files.getJSONObject(i);String name=file.optString("filename");
   if(!name.startsWith(prefix)||!name.endsWith(".json")||!name.matches("[A-Za-z0-9_./-]+")||name.contains("..")||"removed".equals(file.optString("status")))continue;
   if(inspected>=3){incomplete=true;break;}inspected++;
   org.json.JSONObject data=new org.json.JSONObject(PrivateReports.get("contents/"+name+"?ref="+sha,token));
   if(!"base64".equals(data.optString("encoding"))||data.optLong("size",Long.MAX_VALUE)>262144){incomplete=true;continue;}
   org.json.JSONObject report=new org.json.JSONObject(new String(android.util.Base64.decode(data.getString("content"),android.util.Base64.DEFAULT),java.nio.charset.StandardCharsets.UTF_8));
   String status=report.optString("status","").toUpperCase(java.util.Locale.ROOT);
   if("BLOCKED".equals(status)||Boolean.TRUE.equals(report.opt("blocked"))){
    String reason=report.optString("blocker",report.optString("reason","Blocco esplicito nel report"));found=reason.substring(0,Math.min(reason.length(),500));
   }else if(!Boolean.FALSE.equals(report.opt("blocked"))){incomplete=true;}
  }
  return found!=null?found:inspected==0||incomplete?null:"";
 }
 private static final class BlockCacheEntry {
  final String sha,declaration;
  BlockCacheEntry(String s,String d){sha=s;declaration=d;}
 }
 private final java.util.Map<String,BlockCacheEntry> blockCache=new java.util.HashMap<>();
 private String cachedBlock(String group,String sha,String token,long session)throws Exception{
  synchronized(blockCache){
   if(!sessions.isCurrent(session))throw new InterruptedException();
   BlockCacheEntry entry=blockCache.get(group);
   if(entry!=null&&entry.sha.equals(sha))return entry.declaration;
  }
  String declaration=declaredBlock(group,sha,token);
  synchronized(blockCache){
   if(!sessions.isCurrent(session))throw new InterruptedException();
   if(declaration!=null)blockCache.put(group,new BlockCacheEntry(sha,declaration));
  }
  return declaration;
 }
 private long chatRefresh, commitRefresh;
 private final RefreshPair snapshot=new RefreshPair();
 private void abortSnapshot(){snapshot.abort();}
 private void publishStatistic(boolean chat,String label){
  if(!snapshot.pending()){(chat?chatStatsView:privateStatsView).setText(label);return;}
  String[] pair=snapshot.accept(accessEpoch,chat,label);
  if(pair!=null){chatStatsView.setText(pair[0]);privateStatsView.setText(pair[1]);}
 }
 private void refreshDashboard(){if(destroyed)return;web.reload();if(chatRunning||statisticsRunning||snapshot.pending())return;snapshot.begin(accessEpoch);chatStatistics(false);privateStatistics(privateStatsView);}
 private boolean chatRunning;
 private void chatStatistics(){if(!snapshot.pending())chatStatistics(true);}
 private void chatStatistics(boolean showDetails){
  if(chatRunning)return;
  final long refresh=++chatRefresh;
  final long session=sessions.currentSession(),epoch=accessEpoch;
  final String token=sessions.tokenFor(session);
  if(token==null){publishStatistic(true,"Attività chat · accesso FloppyChat non configurato");return;}
  chatRunning=true;if(!snapshot.pending())chatStatsView.setText("Attività chat · verifica…");
  new Thread(()->{
   String[] groups={"LINE-0","LINE-1","LINE-2","LINE-3","LINE-4","LINE-5","LINE-6","LINE-7","PLAN-001-A","PLAN-001-B","PLAN-001-C","PLAN-001-D","PLAN-002-A","PLAN-002-B","PLAN-002-C"};
   int recent=0,late=0,unknown=0,blocked=0,unclassified=0;StringBuilder detail=new StringBuilder();
   java.time.Instant cutoff=java.time.Instant.now().minus(90,java.time.temporal.ChronoUnit.MINUTES);
   for(String group:groups){
    if(!sessions.isCurrent(session)||Thread.currentThread().isInterrupted())break;
    detail.append(group).append(": ");
    try{
     org.json.JSONArray rows=new org.json.JSONArray(PrivateReports.get("commits?sha=main&path=outbox/"+group+"/&per_page=1",token));
     if(rows.length()==0){unknown++;unclassified++;detail.append("nessun aggiornamento trovato");}
     else{String date=rows.getJSONObject(0).getJSONObject("commit").getJSONObject("committer").getString("date");java.time.Instant time=java.time.Instant.parse(date);if(time.isBefore(cutoff)){late++;detail.append("report non aggiornato da oltre 90 min");}else{recent++;detail.append("aggiornamento recente");}detail.append(" · ").append(date);
      try{String sha=rows.getJSONObject(0).getString("sha");String declaration=cachedBlock(group,sha,token,session);if(declaration==null){unclassified++;detail.append(" · blocco non classificabile");}else if(!declaration.isEmpty()){blocked++;detail.append(" · BLOCCO DICHIARATO: ").append(declaration);}else detail.append(" · nessun blocco esplicito nel report esaminato");}catch(Exception e){unclassified++;detail.append(" · report non classificabile");}
     }
    }catch(Exception e){unknown++;unclassified++;detail.append("non verificabile");}
    detail.append("\n");
   }
   final String summary="Chat · "+recent+" recenti · "+late+" in ritardo · "+unknown+" non verificabili · "+blocked+" blocchi dichiarati · "+unclassified+" non classificati";
   final String body=detail.toString();
   runOnUiThread(()->{if(refresh!=chatRefresh)return;chatRunning=false;if(destroyed||epoch!=accessEpoch||!sessions.isCurrent(session))return;publishStatistic(true,summary);if(showDetails)showPrivateDialog(new android.app.AlertDialog.Builder(this).setTitle("Attività delle 15 chat").setMessage(body+"\nIl ritardo del report non dimostra un blocco della chat. La classificazione riguarda soltanto dichiarazioni esplicite nei JSON dell’ultimo aggiornamento.").setPositiveButton("Chiudi",null).create());});
  }).start();
 }
 private boolean statisticsRunning;
 private volatile long accessEpoch;
 private void privateStatistics(TextView target){
  if(statisticsRunning)return;
  final long refresh=++commitRefresh;
  final String token=readCredential("repo");
  if(token==null){publishStatistic(false,"Commit FloppyC · credenziale non configurata");return;}
  final long epoch=accessEpoch;statisticsRunning=true;if(!snapshot.pending())target.setText("Commit FloppyC · aggiornamento…");
  new Thread(()->{
   String result;
   try{
    String since=java.time.Instant.now().minus(24,java.time.temporal.ChronoUnit.HOURS).toString();
    java.util.HashSet<String> ids=new java.util.HashSet<>();
    java.util.LinkedHashSet<String> branches=new java.util.LinkedHashSet<>();branches.add("main");java.util.Map<String,String> heads=new java.util.HashMap<>();
    boolean partial=false;int verified=0,failed=0;
    for(int page=1;page<=3;page++){
     StatsPage response=statsGet("branches?per_page=100&page="+page,token);
     for(int i=0;i<response.rows.length();i++){org.json.JSONObject row=response.rows.getJSONObject(i);String name=row.getString("name");if(name.equals("main")||name.startsWith("line/")||name.startsWith("plan/")||name.startsWith("ci/group-")){branches.add(name);heads.put(name,row.getJSONObject("commit").getString("sha"));}}
     if(!response.more)break;if(page==3)partial=true;
    }
    int attempted=0;
    for(String branch:branches){
     if(Thread.currentThread().isInterrupted()||epoch!=accessEpoch)throw new InterruptedException();
     if(attempted++>=32){partial=true;break;}
     try{
      String head=heads.get(branch);java.time.Instant threshold=java.time.Instant.parse(since);
      CommitSnapshot cached;synchronized(commitCache){cached=commitCache.get(branch);}
      if(head!=null&&cached!=null&&head.equals(cached.head)&&!threshold.isBefore(cached.since)){
       for(java.util.Map.Entry<String,java.time.Instant> item:cached.dates.entrySet())if(!item.getValue().isBefore(threshold))ids.add(item.getKey());
       verified++;continue;
      }
      StatsPage response=statsGet("commits?sha="+java.net.URLEncoder.encode(head==null?branch:head,"UTF-8")+"&since="+java.net.URLEncoder.encode(since,"UTF-8")+"&per_page=100",token);
      java.util.Map<String,java.time.Instant> dates=new java.util.HashMap<>();
      for(int i=0;i<response.rows.length();i++){org.json.JSONObject item=response.rows.getJSONObject(i);String id=item.getString("sha");dates.put(id,java.time.Instant.parse(item.getJSONObject("commit").getJSONObject("committer").getString("date")));ids.add(id);}
      synchronized(commitCache){if(epoch==accessEpoch&&head!=null&&!response.more){if(commitCache.size()>=32&&!commitCache.containsKey(branch))commitCache.clear();commitCache.put(branch,new CommitSnapshot(head,threshold,dates));}}
      verified++;partial|=response.more;
     }catch(Exception e){failed++;partial=true;}
    }
    result=verified==0?"Commit FloppyC · non verificabili":"Commit FloppyC · 24h: "+(partial?"≥":"")+ids.size()+" · "+verified+"/"+branches.size()+" rami"+(partial?" (parziale)":"");

   }catch(Exception e){result="Commit FloppyC · lettura non riuscita";}
   final String label=result;runOnUiThread(()->{if(refresh!=commitRefresh)return;statisticsRunning=false;if(!destroyed&&epoch==accessEpoch)publishStatistic(false,label);});
  }).start();
 }

 private long verificationRequest;
 private void verifyAccess(){
  final long request=++verificationRequest,epoch=accessEpoch;
  final String[] repos={"FloppyChat","FloppyCert","FloppyCert-A","FloppyCert-B","FloppyCert-C","FloppyC"};
  final String[] tokens={sessions.tokenFor(sessions.currentSession()),readCredential("cert"),readCredential("cert"),readCredential("cert"),readCredential("cert"),readCredential("repo")};
  new Thread(()->{StringBuilder result=new StringBuilder();for(int i=0;i<repos.length;i++){result.append(repos[i]).append(": ");if(tokens[i]==null){result.append("non configurato\n");continue;}try{java.net.URL url=new java.net.URL("https://api.github.com/repos/gattomarcomix/"+repos[i]+"/commits?per_page=1");javax.net.ssl.HttpsURLConnection conn=(javax.net.ssl.HttpsURLConnection)url.openConnection();try{conn.setInstanceFollowRedirects(false);conn.setConnectTimeout(10000);conn.setReadTimeout(10000);conn.setRequestProperty("Authorization","Bearer "+tokens[i]);conn.setRequestProperty("Accept","application/vnd.github+json");int status=conn.getResponseCode();result.append(status==200?"lettura disponibile":"accesso non verificato (HTTP "+status+")");}finally{conn.disconnect();}}catch(Exception e){result.append("verifica non riuscita");}result.append("\n");}runOnUiThread(()->{if(!destroyed&&epoch==accessEpoch&&request==verificationRequest)showPrivateDialog(new android.app.AlertDialog.Builder(this).setTitle("Verifica accessi in lettura").setMessage(result.toString()).setPositiveButton("Chiudi",null).create());});}).start();
 }
 private void login(){if(authThread!=null&&authThread.isAlive())return;if(sessions.currentSession()>=0){chooseReport();return;}if(BuildConfig.GITHUB_CLIENT_ID.isEmpty()){new android.app.AlertDialog.Builder(this).setTitle("Accesso GitHub non configurato").setMessage("Questa versione non contiene il Client ID pubblico della GitHub App. La dashboard pubblica resta disponibile.").setPositiveButton("Chiudi",null).show();return;}startAuth(BuildConfig.GITHUB_CLIENT_ID);}
 private void openGitHub(){try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("https://github.com/login/device")));}catch(android.content.ActivityNotFoundException e){cancelAuth();Toast.makeText(this,"Browser non disponibile",Toast.LENGTH_LONG).show();}}
 private void showPrivateDialog(android.app.AlertDialog dialog){
  if(destroyed)return;
  if(privateDialog!=null)privateDialog.dismiss();
  privateDialog=dialog;dialog.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);
  dialog.setOnDismissListener(d->{if(privateDialog==dialog)privateDialog=null;});dialog.show();
 }
 private void dismissAuthDialog(){if(authDialog!=null){authDialog.dismiss();authDialog=null;}}
 private void cancelAttempt(long attempt){if(!destroyed&&uiAttempt==attempt&&sessions.currentSession()<0)cancelAuth();}
 private void startAuth(String id){final long attempt=sessions.beginAuthentication();uiAttempt=attempt;authThread=new Thread(()->{try{DeviceAuth.Challenge ch=DeviceAuth.begin(id);runOnUiThread(()->{if(destroyed||uiAttempt!=attempt)return;authDialog=new android.app.AlertDialog.Builder(this).setTitle("Autorizza su GitHub").setMessage("Codice: "+ch.userCode+"\nInserisci questo codice nella pagina GitHub.").setPositiveButton("Riapri GitHub",(d,w)->{if(uiAttempt==attempt&&sessions.currentSession()<0)openGitHub();}).setNegativeButton("Annulla",(d,w)->cancelAttempt(attempt)).setOnCancelListener(d->cancelAttempt(attempt)).create();authDialog.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);authDialog.show();openGitHub();});String token=DeviceAuth.await(id,ch);if(Thread.currentThread().isInterrupted()||destroyed)return;runOnUiThread(()->{if(!destroyed&&uiAttempt==attempt&&sessions.completeAuthentication(attempt,token)){uiAttempt=-1;dismissAuthDialog();abortSnapshot();accessEpoch++;boolean saved=rememberSession(token);updateConnection();verifyIdentity();if(saved)Toast.makeText(this,"Autorizzazione ricevuta; accesso ai report da verificare",Toast.LENGTH_LONG).show();}});}catch(InterruptedException e){Thread.currentThread().interrupt();}catch(Exception e){runOnUiThread(()->{if(!destroyed&&uiAttempt==attempt&&sessions.currentSession()<0){uiAttempt=-1;dismissAuthDialog();Toast.makeText(this,"Autorizzazione non completata",Toast.LENGTH_LONG).show();}});}});authThread.start();}
 private void chooseReport(){String[] groups={"LINE-0","LINE-1","LINE-2","LINE-3","LINE-4","LINE-5","LINE-6","LINE-7","PLAN-001-A","PLAN-001-B","PLAN-001-C","PLAN-001-D","PLAN-002-A","PLAN-002-B","PLAN-002-C"};new android.app.AlertDialog.Builder(this).setTitle("Report privati").setItems(groups,(d,i)->readReport(groups[i])).setNegativeButton("Chiudi",null).setNeutralButton("Disconnetti",(d,w)->cancelAuth()).show();}
 private void readReport(String group){if(reportThread!=null&&reportThread.isAlive())return;final long reportSession=sessions.currentSession();final String token=sessions.tokenFor(reportSession);if(token==null)return;reportThread=new Thread(()->{String result;try{result=PrivateReports.latest(group,token);}catch(PrivateReports.AccessException e){result=e.status==401||e.status==403||e.status==404?"Accesso non verificabile (HTTP "+e.status+"). Non significa report assente.":"GitHub HTTP "+e.status;}catch(Exception e){result="Lettura non completata";}final String body=result;runOnUiThread(()->{if(destroyed||!sessions.isCurrent(reportSession)||sessions.tokenFor(reportSession)!=token)return;TextView text=new TextView(this);text.setText(body);text.setTextIsSelectable(false);text.setPadding(24,16,24,16);ScrollView scroll=new ScrollView(this);scroll.addView(text);showPrivateDialog(new android.app.AlertDialog.Builder(this).setTitle(group).setView(scroll).setPositiveButton("Chiudi",null).create());});});reportThread.start();}
 private void cancelAuth(){invalidateMemory();if(!vault().edit().remove("chat.iv").remove("chat.data").remove("iv").remove("data").commit())Toast.makeText(this,"Rimozione della credenziale salvata non riuscita",Toast.LENGTH_LONG).show();}
 private void invalidateMemory(){if(settingsDialog!=null){settingsDialog.dismiss();settingsDialog=null;}accountLogin=null;accountName=null;accountAvatar=null;identitySession=-1;identityRunning=false;abortSnapshot();chatRefresh++;commitRefresh++;chatRunning=false;statisticsRunning=false;synchronized(blockCache){sessions.logout();blockCache.clear();}accessEpoch++;synchronized(commitCache){commitCache.clear();}if(chatStatsView!=null)chatStatsView.setText("Attività chat · tocca per verificare");if(privateStatsView!=null)privateStatsView.setText("Statistiche private · tocca per aggiornare");uiAttempt=-1;dismissAuthDialog();if(privateDialog!=null){privateDialog.dismiss();privateDialog=null;}updateConnection();if(reportThread!=null)reportThread.interrupt();if(authThread!=null)authThread.interrupt();}
 @Override protected void onDestroy(){destroyed=true;invalidateMemory();if(web!=null){web.destroy();web=null;}super.onDestroy();}
}
