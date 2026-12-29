#include <ESP8266WiFi.h>
extern "C" {
#include "user_interface.h"
}
static char target[33]="";
static uint8_t ap[6]={0};
static bool locked=false, busy=false, active=false, ready=false;
static int channel=0, measurement=0;
static unsigned long last=0, lease=0;
static char line[40]; static uint8_t pos=0;
void scanDone(void* info, STATUS status) {
  int best=-127; bss_info* chosen=nullptr;
  if(status==OK){
    for(bss_info* p=(bss_info*)info;p;p=STAILQ_NEXT(p,next)){
      if(p->ssid_len!=strlen(target)||memcmp(p->ssid,target,p->ssid_len))continue;
      if(locked&&memcmp(p->bssid,ap,6))continue;
      if(p->rssi>best){best=p->rssi;chosen=p;}
    }
  }
  if(chosen){if(!locked){memcpy(ap,chosen->bssid,6);channel=chosen->channel;locked=true;}measurement=best;} else measurement=0;
  busy=false; ready=true;
}
void setup(){
  Serial.begin(115200); WiFi.persistent(false); WiFi.mode(WIFI_STA);
  WiFi.disconnect(false); wifi_station_set_auto_connect(0); wifi_station_set_reconnect_policy(false);
  Serial.println("RSSI_READY");
}
void loop(){
  while(Serial.available()){
    char c=Serial.read();
    if(c=='\n'){
      line[pos]=0;
      if(!strcmp(line,"STOP")){active=false;Serial.println("STOPPED");}
      else if(!strcmp(line,"PING")){lease=millis();}
      else if(!busy){
        if(!strncmp(line,"SET:",4)&&strlen(line+4)>0&&strlen(line+4)<=32){
          strcpy(target,line+4);locked=false;channel=0;active=true;lease=millis();Serial.println("STARTED");
        }
      }pos=0;
    }else if(c!='\r'&&pos<sizeof(line)-1)line[pos++]=c;
  }
  if(active&&millis()-lease>10000){active=false;Serial.println("STOPPED");}
  if(ready){ready=false; if(measurement)Serial.printf("RSSI,%lu,%d,%d\n",millis(),measurement,channel);else Serial.println("MISS");}
  if(active&&!busy&&millis()-last>320){
    scan_config cfg={};cfg.ssid=(uint8_t*)target;cfg.bssid=locked?ap:nullptr;cfg.channel=channel;cfg.show_hidden=0;cfg.scan_type=WIFI_SCAN_TYPE_PASSIVE;cfg.scan_time.passive=250;
    busy=true;last=millis();if(!wifi_station_scan(&cfg,scanDone)){busy=false;Serial.println("RETRY");}
  }
  delay(10);
}
