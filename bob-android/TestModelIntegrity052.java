package pl.localagent.ai;
import java.io.*;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.Locale;
public class TestModelIntegrity052{
 public static void main(String[] args)throws Exception{
  byte[] bytes=new byte[130000];for(int i=0;i<bytes.length;i++)bytes[i]=(byte)(i%251);
  File p=File.createTempFile("bob-integrity",".gguf").getCanonicalFile();
  try{
   Files.write(p.toPath(),bytes);StringBuilder sha=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(bytes))sha.append(String.format(Locale.ROOT,"%02x",b&255));
   if(!ModelIntegrity052.check(p,bytes.length,sha.toString()).contains("zgodna"))throw new AssertionError();
   if(!ModelIntegrity052.check(p,bytes.length+1,sha.toString()).contains("Rozmiar pliku nie zgadza"))throw new AssertionError();
   bytes[0]=42;Files.write(p.toPath(),bytes);if(!ModelIntegrity052.check(p,bytes.length,sha.toString()).contains("nie zgadza"))throw new AssertionError();
   if(!java.util.Arrays.equals(bytes,Files.readAllBytes(p.toPath())))throw new AssertionError();
  }finally{p.delete();}
  if(!ModelIntegrity052.requested("Sprawdź plik modelu")||ModelIntegrity052.requested("Pobierz plik modelu"))throw new AssertionError();
  System.out.println("PASS: actual streaming SHA, size mismatch, byte corruption, no write.");
 }
}
