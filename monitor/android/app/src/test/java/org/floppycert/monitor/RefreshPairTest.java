package org.floppycert.monitor;
import org.junit.Test;
import static org.junit.Assert.*;
public class RefreshPairTest {
 @Test public void chatFirst(){RefreshPair p=new RefreshPair();p.begin(1);assertNull(p.accept(1,true,"chat"));assertArrayEquals(new String[]{"chat","commits"},p.accept(1,false,"commits"));assertFalse(p.pending());}
 @Test public void commitsFirst(){RefreshPair p=new RefreshPair();p.begin(1);assertNull(p.accept(1,false,"commits"));assertArrayEquals(new String[]{"chat","commits"},p.accept(1,true,"chat"));}
 @Test public void logout(){RefreshPair p=new RefreshPair();p.begin(1);p.accept(1,true,"private");p.abort();assertNull(p.accept(1,false,"late"));assertFalse(p.pending());}
 @Test public void staleEpoch(){RefreshPair p=new RefreshPair();p.begin(1);p.accept(1,true,"old");p.begin(2);assertNull(p.accept(1,false,"old"));assertNull(p.accept(2,false,"new commits"));assertArrayEquals(new String[]{"new chat","new commits"},p.accept(2,true,"new chat"));}
 @Test public void unavailableCredential(){RefreshPair p=new RefreshPair();p.begin(1);assertNull(p.accept(1,true,"not configured"));assertArrayEquals(new String[]{"not configured","commits"},p.accept(1,false,"commits"));}
 @Test public void noSecondPublication(){RefreshPair p=new RefreshPair();p.begin(1);p.accept(1,true,"chat");p.accept(1,false,"commits");assertNull(p.accept(1,true,"late"));}
 @Test public void duplicateChatCannotReplaceFirstResult(){RefreshPair p=new RefreshPair();p.begin(1);assertNull(p.accept(1,true,"first"));assertNull(p.accept(1,true,"duplicate"));assertArrayEquals(new String[]{"first","commits"},p.accept(1,false,"commits"));}
 @Test public void duplicateCommitsCannotReplaceFirstResult(){RefreshPair p=new RefreshPair();p.begin(1);assertNull(p.accept(1,false,"first"));assertNull(p.accept(1,false,"duplicate"));assertArrayEquals(new String[]{"chat","first"},p.accept(1,true,"chat"));}
 @Test public void nullCannotEraseAcceptedResult(){RefreshPair p=new RefreshPair();p.begin(1);p.accept(1,true,"first");assertNull(p.accept(1,true,null));assertArrayEquals(new String[]{"first","commits"},p.accept(1,false,"commits"));}
}
