package org.floppycert.monitor;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.net.Uri;
import android.content.Intent;
import android.widget.*;
public class MainActivity extends Activity {
 private static final String HOME="https://gattomarcomix.github.io/FloppyCert/monitor/";
 private WebView web;
 private Thread authThread; private volatile String sessionToken; private volatile boolean destroyed;
 @Override public void onCreate(Bundle b){super.onCreate(b);
 LinearLayout root=new LinearLayout(this);root.setOrientation(1);
 Button reload=new Button(this);reload.setText("Aggiorna dashboard");root.addView(reload); Button login=new Button(this);login.setText("Report privati · Accedi a GitHub");root.addView(login);login.setOnClickListener(v->login());
 web=new WebView(this);root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
 WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
 web.setWebViewClient(new WebViewClient(){@Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest req){Uri u=req.getUrl();if("https".equals(u.getScheme())&&"gattomarcomix.github.io".equals(u.getHost())&&u.getPath()!=null&&u.getPath().startsWith("/FloppyCert/monitor/"))return false;if("https".equals(u.getScheme()))try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(android.content.ActivityNotFoundException ignored){}return true;}});
 reload.setOnClickListener(v->web.reload());web.loadUrl(HOME);
 }
 private void login(){if(authThread!=null&&authThread.isAlive())return;if(sessionToken!=null){new android.app.AlertDialog.Builder(this).setTitle("Sessione GitHub").setMessage("Sessione attiva in memoria. La consultazione dei report non è ancora collegata.").setPositiveButton("Chiudi",null).setNegativeButton("Disconnetti",(d,w)->sessionToken=null).show();return;} EditText field=new EditText(this);field.setSingleLine(true);field.setHint("Client ID GitHub App");new android.app.AlertDialog.Builder(this).setTitle("Configurazione GitHub App").setMessage("Inserisci il Client ID pubblico della GitHub App autorizzata. Non inserire password o token.").setView(field).setNegativeButton("Annulla",null).setPositiveButton("Continua",(d,w)->startAuth(field.getText().toString().trim())).show();}
 private void startAuth(String id){authThread=new Thread(()->{try{DeviceAuth.Challenge ch=DeviceAuth.begin(id);runOnUiThread(()->{if(destroyed)return;new android.app.AlertDialog.Builder(this).setTitle("Autorizza su GitHub").setMessage("Codice: "+ch.userCode+"\nApri GitHub e inserisci il codice.").setPositiveButton("Apri GitHub",(d,w)->{try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("https://github.com/login/device")));}catch(android.content.ActivityNotFoundException e){cancelAuth();}}).setNegativeButton("Annulla",(d,w)->cancelAuth()).setOnCancelListener(d->cancelAuth()).show();});String token=DeviceAuth.await(id,ch);if(Thread.currentThread().isInterrupted()||destroyed)return;sessionToken=token;runOnUiThread(()->{if(!destroyed)Toast.makeText(this,"Autorizzazione ricevuta; accesso ai report da verificare",Toast.LENGTH_LONG).show();});}catch(InterruptedException e){Thread.currentThread().interrupt();}catch(Exception e){runOnUiThread(()->{if(!destroyed)Toast.makeText(this,"Autorizzazione non completata",Toast.LENGTH_LONG).show();});}});authThread.start();}
 private void cancelAuth(){if(authThread!=null)authThread.interrupt();sessionToken=null;}
 @Override protected void onDestroy(){destroyed=true;cancelAuth();if(web!=null){web.destroy();web=null;}super.onDestroy();}
}
