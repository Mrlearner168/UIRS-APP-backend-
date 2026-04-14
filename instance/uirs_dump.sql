PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;
CREATE TABLE stations (
	id INTEGER NOT NULL, 
	station_id VARCHAR(50) NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	address VARCHAR(200) NOT NULL, 
	latitude FLOAT NOT NULL, 
	longitude FLOAT NOT NULL, 
	type VARCHAR(50) NOT NULL, 
	contact VARCHAR(100), 
	facebook VARCHAR(200), 
	PRIMARY KEY (id), 
	UNIQUE (station_id)
);
INSERT INTO stations VALUES(1,'02883jj39','Igbaras Police station','M. Ezpeleta Street Barangay 4 Poblacion, Igbaras, Iloilo, Philippines',10.716385736469803191,122.26565667508907609,'PNP','09455068102',NULL);
INSERT INTO stations VALUES(2,'6288wjiw','Igbaras BFP','M. Ezpeleta Street Barangay 4 Poblacion, Igbaras, Iloilo, Philippines',10.716269827455704444,122.26559460884993768,'BFP','09455068105',NULL);
INSERT INTO stations VALUES(3,'719uwi38','Igbaras rescue team','Gentica Street Barangay 4 Poblacion, Igbaras, Iloilo, Philippines',10.716471189817568188,122.26539997450254304,'Rescuer','09455068106',NULL);
INSERT INTO stations VALUES(4,'682ywueue3','Guimbal police station','Gimeno Street Libo-On Gonzales, Guimbal, Iloilo, Philippines',10.66153245347392442,122.32204977379274169,'PNP','09455068107',NULL);
INSERT INTO stations VALUES(6,'7293uwi38','Igbaras ambulance unit','Gentica Street Barangay 4 Poblacion, Igbaras, Iloilo, Philippines',10.716670876944377255,122.26559199177427217,'Ambulance','09455068111',NULL);
INSERT INTO stations VALUES(7,'62838ejje','Iloilo saint Paul ambulance unit','Bonifacio Drive Sampaguita, Iloilo City, Philippines',10.702918318300859823,122.5673375515045791,'Ambulance','09455672819',NULL);
INSERT INTO stations VALUES(8,'Yekbbskwk','Example station','Gentica Street Barangay 4 Poblacion, Igbaras, Iloilo, Philippines',10.716596359782741387,122.26554131876997644,'Ambulance','09455068112',NULL);
CREATE TABLE users (
	id INTEGER NOT NULL, 
	"lastName" VARCHAR(50) NOT NULL, 
	"firstName" VARCHAR(50) NOT NULL, 
	email VARCHAR(100) NOT NULL, 
	phone VARCHAR(20) NOT NULL, 
	age INTEGER, 
	avatar VARCHAR(200), 
	password_hash TEXT NOT NULL, 
	role VARCHAR(20), 
	role_status VARCHAR(20), 
	station_id INTEGER, 
	status VARCHAR(20), 
	is_trashed BOOLEAN, 
	created_at DATETIME, 
	updated_at DATETIME, 
	id_type VARCHAR(50), 
	id_number VARCHAR(100), 
	id_front_path VARCHAR(200), 
	id_back_path VARCHAR(200), 
	selfie_path VARCHAR(200), is_head BOOLEAN DEFAULT 0, 
	PRIMARY KEY (id), 
	UNIQUE (email), 
	UNIQUE (phone), 
	FOREIGN KEY(station_id) REFERENCES stations (id)
);
INSERT INTO users VALUES(1,'Erdao','Rogelio','rogu.erdao.ui@phinmaed.com','09455068102',23,'20251101155151_avatar.webp','$2b$12$gToH7qSPaRm8Jg8PNjYcWuPnTlI0LnzriHZ6w/wYo4Z1COHHkBNaK','admin','none',NULL,'active',0,'2025-09-29 15:53:30','2025-11-01 11:42:01','Student''s ID','0947292','validate_id/front_id/gallery_image_2025-09-29T15-52-37-323Z.jpg','validate_id/back_id/gallery_image_2025-09-29T15-52-51-672Z.jpg','validate_id/selfie_with_id/gallery_image_2025-09-29T15-52-57-871Z.jpg',0);
INSERT INTO users VALUES(2,'Erdao ','Johanna','johanna@gmail.com','09455068103',22,NULL,'$2b$12$641XaepMic/K.CtpauIyNuDyUzTG7kmulcYRAjsaliTYkwEEogfCi','responder_personnel','accepted',2,'active',0,'2025-10-02 14:10:36','2025-10-29 04:09:34','Student''s ID','0927726277272','validate_id/front_id/gallery_image_2025-10-02T14-09-11-667Z.jpg','validate_id/back_id/gallery_image_2025-10-02T14-09-37-161Z.jpg','validate_id/selfie_with_id/gallery_image_2025-10-02T14-09-45-526Z.jpg',1);
INSERT INTO users VALUES(3,'Erdao','rogerskie','rogerskie@gmail.com','09455068109',23,'20251029215658_avatar.jpeg','$2b$12$Ve5it.4gDgP4C2IFUQ/eM.NSd/qATepni3.cm3mwE0FsXEhCdIKcm','user','accepted',NULL,'active',0,'2025-10-02 14:31:24','2025-10-29 13:56:58','National ID','62ii3jei2i2','validate_id/front_id/gallery_image_2025-10-02T14-30-15-562Z.jpg','validate_id/back_id/gallery_image_2025-10-02T14-30-21-317Z.jpg','validate_id/selfie_with_id/gallery_image_2025-10-02T14-30-28-069Z.jpg',1);
INSERT INTO users VALUES(4,'Erdao','Aya','aya@gmail.com','09455068110',22,'20251101162958_avatar.webp','$2b$12$P./wlUNeOYP7Wr2cSHJXNuN91PTznW1HEkKtmavK3/ZAmDBjvH9jK','responder_head','none',2,'active',0,'2025-10-02 15:22:07','2025-11-01 08:29:58','National ID','62iii22','validate_id/front_id/gallery_image_2025-10-02T15-21-05-537Z.jpg','validate_id/back_id/gallery_image_2025-10-02T15-21-11-419Z.jpg','validate_id/selfie_with_id/gallery_image_2025-10-02T15-21-18-846Z.jpg',1);
INSERT INTO users VALUES(5,'User ','Example ','Exampleuser1@gmail.com','09681245736',23,NULL,'$2b$12$AtspYYbw3Qxvmk7Pd99.suge16RoxxBIaXITh7Kyp/MFNOlOSja1i','responder_personnel','none',6,'active',0,'2025-10-06 09:12:38','2025-10-27 17:51:40','Driver''s License','6288hwkkw','validate_id/front_id/gallery_image_2025-10-06T09-10-49-587Z.jpg','validate_id/back_id/gallery_image_2025-10-06T09-11-01-007Z.jpg','validate_id/selfie_with_id/gallery_image_2025-10-06T09-11-13-136Z.jpg',1);
INSERT INTO users VALUES(6,'User','Example','exampleuser2@gmail.com','0945576457894',23,NULL,'$2b$12$VdKoZVnz4YNxTfkh6iFdDe6h7kF62dFGj0frbFcC1B9H8ls5fmO06','responder_head','none',3,'inactive',0,'2025-10-06 09:14:52','2025-10-30 10:25:42','National ID','72999wjj2','validate_id/front_id/gallery_image_2025-10-06T09-13-53-490Z.jpg','validate_id/back_id/gallery_image_2025-10-06T09-14-03-403Z.jpg','validate_id/selfie_with_id/gallery_image_2025-10-06T09-14-14-332Z.jpg',1);
INSERT INTO users VALUES(7,'Erdao','Rogers','erdao246@gmail.com','+639455068102',23,NULL,'$2b$12$j3Lhs2kVZWwpLb8Q2jmdOeqjnrjEd0gJWtJGhZcHLUIkZuTgGdOsy','user','none',NULL,'inactive',0,'2025-11-02 12:56:39','2025-11-02 12:56:39','Student''s ID','04-2223-031574','validate_id/front_id/camera_image_2025-11-02T12-54-37-258Z.webp','validate_id/back_id/camera_image_2025-11-02T12-54-51-879Z.webp','validate_id/selfie_with_id/gallery_image_2025-11-02T12-55-20-157Z.webp',0);
INSERT INTO users VALUES(8,'Erdao','Francis Martin','guerdao27@gmail.com','+639959214119',28,NULL,'$2b$12$DhQkhD3DVq4hRuMH1.CvjeRro60dsftLqukmh/RbjKppPuSBigepS','user','none',NULL,'active',0,'2025-11-02 13:07:09','2025-11-02 13:08:19','National ID','364826351968','validate_id/front_id/camera_image_2025-11-02T13-02-44-564Z.webp','validate_id/back_id/camera_image_2025-11-02T13-03-11-375Z.webp','validate_id/selfie_with_id/camera_image_2025-11-02T13-03-51-958Z.webp',0);
CREATE TABLE refresh_token (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	token VARCHAR(200) NOT NULL, 
	expires_at DATETIME NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	UNIQUE (token)
);
INSERT INTO refresh_token VALUES(1,1,'5e83e68a-59f0-42fb-867d-366f47a911ed','2025-10-29 15:57:12.596905','2025-09-29 15:57:12');
INSERT INTO refresh_token VALUES(2,1,'98b56c9e-f096-4fa7-a3b2-5f53482103bb','2025-11-01 14:06:41.789204','2025-10-02 14:06:41');
INSERT INTO refresh_token VALUES(3,1,'5b857024-d616-4ec1-a4ea-c4d4612d5cf0','2025-11-01 14:31:39.546031','2025-10-02 14:31:39');
INSERT INTO refresh_token VALUES(4,4,'01af9495-5755-4456-ac54-bca53e466f1b','2025-11-02 10:15:48.743361','2025-10-03 10:15:48');
INSERT INTO refresh_token VALUES(8,4,'d937dfa2-fdaa-4b46-b251-b9f195f0fa7b','2025-11-03 00:50:02.622218','2025-10-04 00:50:02');
INSERT INTO refresh_token VALUES(10,4,'c431f477-ec6c-40c4-82a8-86666aa4c83a','2025-11-05 09:34:07.040924','2025-10-06 09:34:07');
INSERT INTO refresh_token VALUES(11,2,'13fd5550-3755-49a5-8c6f-368b62989f52','2025-11-17 16:08:05.704441','2025-10-18 16:08:05');
INSERT INTO refresh_token VALUES(12,1,'b26db9bf-a28f-4736-b4f2-bb8d12a433f5','2025-11-17 16:08:44.630943','2025-10-18 16:08:44');
INSERT INTO refresh_token VALUES(14,2,'cd6d16f7-0aec-41e3-9280-6da81f85d377','2025-11-20 14:17:01.514551','2025-10-21 14:17:01');
INSERT INTO refresh_token VALUES(15,4,'f7857891-a6cd-4cc6-8041-045ea667c16f','2025-11-20 14:17:53.779230','2025-10-21 14:17:53');
INSERT INTO refresh_token VALUES(17,2,'ecc86d40-a621-4412-9660-7110f15f9967','2025-11-20 14:23:02.027345','2025-10-21 14:23:02');
INSERT INTO refresh_token VALUES(18,4,'f341d0ca-db25-42bf-925c-5fca56628ee2','2025-11-23 12:21:01.370867','2025-10-24 12:21:01');
INSERT INTO refresh_token VALUES(19,1,'5ce2ed7d-372a-4494-8442-a5a7af9e3d5c','2025-11-23 14:06:34.012224','2025-10-24 14:06:34');
INSERT INTO refresh_token VALUES(27,4,'f9c5f557-78a8-46d0-8a9c-8cd7fbf6880f','2025-11-25 16:47:04.957942','2025-10-26 16:47:04');
INSERT INTO refresh_token VALUES(28,4,'5ee1cda8-a66d-4571-864a-3866d74d149d','2025-11-26 08:13:02.095648','2025-10-27 08:13:02');
INSERT INTO refresh_token VALUES(34,5,'d7e69be8-3162-4c9a-ad45-ac03baff234d','2025-11-27 08:24:42.770115','2025-10-28 08:24:42');
INSERT INTO refresh_token VALUES(39,1,'9108682d-6ed1-432a-a430-784442b6e61b','2025-11-29 07:36:00.357590','2025-10-30 07:36:00');
INSERT INTO refresh_token VALUES(46,4,'09d66d7a-fe73-4fda-a9b3-85ff56e33fdc','2025-11-29 10:19:22.702848','2025-10-30 10:19:22');
INSERT INTO refresh_token VALUES(52,4,'7c0aee67-fb50-40f0-a555-5a7cc5ddfa65','2025-11-30 03:28:38.812886','2025-10-31 03:28:38');
INSERT INTO refresh_token VALUES(53,1,'fd1d7264-ff87-49e5-9080-936f98cdc885','2025-11-30 05:59:07.738675','2025-10-31 05:59:07');
INSERT INTO refresh_token VALUES(54,2,'f37c362f-b359-4818-b418-f68dfa11c3fe','2025-11-30 13:47:57.397282','2025-10-31 13:47:57');
INSERT INTO refresh_token VALUES(56,4,'a7c9d038-c66c-4f80-8ed1-6393d920a350','2025-11-30 14:11:27.064029','2025-10-31 14:11:27');
INSERT INTO refresh_token VALUES(57,4,'db561b8d-984f-4c35-acba-2bbd576f69b9','2025-11-30 14:18:16.745347','2025-10-31 14:18:16');
INSERT INTO refresh_token VALUES(58,4,'3edced0e-3c5e-4983-ab04-3acdcfd790b9','2025-11-30 14:18:18.034627','2025-10-31 14:18:18');
INSERT INTO refresh_token VALUES(59,2,'e67a3c7e-c731-40ec-8fae-242f6f8741c0','2025-11-30 14:19:54.319110','2025-10-31 14:19:54');
INSERT INTO refresh_token VALUES(60,7,'9917f0d4-a1af-4ca4-9b6c-5251ad323f17','2025-12-01 04:00:51.352627','2025-11-01 04:00:51');
INSERT INTO refresh_token VALUES(61,7,'368bb4b1-a693-43b2-8eef-57890a277d5a','2025-12-01 04:01:40.328003','2025-11-01 04:01:40');
INSERT INTO refresh_token VALUES(62,7,'152c30a2-2784-46b5-9f45-1a5edfe9d439','2025-12-01 04:02:07.270254','2025-11-01 04:02:07');
INSERT INTO refresh_token VALUES(63,1,'2ad420ce-81c7-4e31-988c-e1c45d6aeca9','2025-12-01 04:51:19.058257','2025-11-01 04:51:19');
INSERT INTO refresh_token VALUES(64,6,'66f5bf82-2bb0-473e-b483-4ca716a59c16','2025-12-01 14:03:59.458958','2025-11-01 14:03:59');
INSERT INTO refresh_token VALUES(66,2,'e2b79dc7-9470-46db-825a-eed36e1150e2','2025-12-01 14:43:01.003871','2025-11-01 14:43:01');
INSERT INTO refresh_token VALUES(67,8,'20afe6a0-7e1e-4389-9b7f-ab797eeca1f1','2025-12-02 13:07:31.460603','2025-11-02 13:07:31');
INSERT INTO refresh_token VALUES(69,8,'b7ecbe24-6371-44f3-b379-9737d8fd2830','2025-12-02 13:08:34.832519','2025-11-02 13:08:34');
INSERT INTO refresh_token VALUES(72,1,'a052018c-2b45-42ca-97d3-b1cd9eab7acc','2025-12-02 13:18:58.798547','2025-11-02 13:18:58');
INSERT INTO refresh_token VALUES(73,1,'44b765bb-3374-44f7-bd96-68dd5c16de43','2025-12-02 15:14:29.299972','2025-11-02 15:14:29');
CREATE TABLE responder_location (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	latitude FLOAT NOT NULL, 
	longitude FLOAT NOT NULL, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO responder_location VALUES(2,2,10.735908500000000742,122.26930509999999686,'2025-11-02 15:10:21.920293');
INSERT INTO responder_location VALUES(3,6,10.735907799999999667,122.26930550000000152,'2025-10-31 13:53:43.356498');
INSERT INTO responder_location VALUES(5,5,37.421998299999998493,-122.08400000000000318,'2025-10-30 10:37:26.502906');
INSERT INTO responder_location VALUES(6,4,10.735907900000000835,122.26930539999999325,'2025-11-01 11:04:29.176257');
CREATE TABLE fcm_tokens (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	fcm_token TEXT NOT NULL, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO fcm_tokens VALUES(2,4,'fB5-7Q8CQRC-FZfuzgrTaw:APA91bEiYr6tnq09bkaPOVYLKEmp3MFMId07fN-SEGKgEcgCkthJKTXLGCNeIoTKxsYB6-7pBSapleX3DybvYV-dCDyoxcZtcqO2pCtZPcRzOPSAtbfTe5M','2025-10-04 00:43:37','2025-10-21 06:02:45');
INSERT INTO fcm_tokens VALUES(9,1,'dtumFsU8QhyZf5Kurm6XJB:APA91bHLQ2NjSxYZVWRrKsL6g82oRB1x9Y7IVfVll4A6IyO2bkGQVuyRXUeGTJ_ZelupUPOlRMeNRQ7-67CzodbIF6_sEsENm2MlPXUTEgc_kv6egH5L4D0','2025-10-24 14:06:37','2025-10-31 12:07:37');
INSERT INTO fcm_tokens VALUES(14,4,'egMt_QOKSZaeKdQhgnjb3c:APA91bFJx0-TNhhkNiJuPOvUeVn-CMZ4eJD9mmeUniQuuz6vp67CXCsyJA6Nwt9BB2BTxf-ca1OsVj_Ia9g0xWM8xt8MkZwEh8lEgblAHh9cWqbyHYWyVbU','2025-10-31 14:11:28','2025-10-31 14:18:18');
INSERT INTO fcm_tokens VALUES(15,1,'cGCtL_mEQJWMntTLBO7Nzf:APA91bGZ6wQ-t4k_eA3LraiAirHeN6rohVPH9nxIlMKB9p0M9nH0irrH7xrW2vmfdD_HCggDIHcAVsXZmv5LWcUbSGJqYuBbyQWD_8zuG_BEDuflil4yfC8','2025-11-01 04:51:22','2025-11-01 04:51:22');
INSERT INTO fcm_tokens VALUES(16,1,'eMy1JevbTkCIm1LZNIYrHJ:APA91bHVCpiJrkTs51kzQ0bfJM62RIC_pj-NfM9FWQaaxH_7SpZID9602wvB3pehbXgIdsmOHpr9BTazvvzbgyOi6Z_-335GPpYo7oU_QsofNWhIX_s49kY','2025-11-01 07:00:52','2025-11-02 13:19:01');
INSERT INTO fcm_tokens VALUES(17,2,'f9NuyWtFSS-dCILKsTLJIB:APA91bG92ZxvT0YHur1hMJw5u81kjEmExkG8QRtORjerHzUTneAosEbt8oiyL-dHDfAByJqUxV6CPjn6c-ufJVcrotjLrLBEK1jUwcyErFTLyLgmjUcBMuM','2025-11-01 14:43:04','2025-11-01 14:43:04');
INSERT INTO fcm_tokens VALUES(18,1,'eZeqEtRDRsGrjSRYBifoXC:APA91bEo2J_1rOT0tojKcxcfKLitY4R5phv9QGwg8chPbzQAc6hTqUJ2gN1okXS_daJ69yvDF-fSvMIIlfwUH8ciwUuLYPAf0NUf850eQy7tkdWMcDauHNE','2025-11-02 14:12:03','2025-11-02 14:35:50');
INSERT INTO fcm_tokens VALUES(19,1,'cd_JSD1ASEm4r08tzIwgbu:APA91bG-sZaXPWAdCW5iZ-1PrFklN3CrmpY28XVsieQhLtZKotI68UM6ocxHZl4JJwoV0FhphhDVPd4hkhkGlfxEvF24sbOJRvDbqtezxex2DXRlzdH08ZI','2025-11-02 15:05:50','2025-11-02 15:56:53');
CREATE TABLE otp_codes (
	id INTEGER NOT NULL, 
	user_id INTEGER, 
	contact_type VARCHAR(20) NOT NULL, 
	contact VARCHAR(100) NOT NULL, 
	otp VARCHAR(6) NOT NULL, 
	expires_at DATETIME NOT NULL, 
	used BOOLEAN, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO otp_codes VALUES(1,7,'email','erdao246@gmail.com','953202','2025-11-01 04:51:49.470734',1,'2025-11-01 04:46:49','2025-11-01 04:47:11');
INSERT INTO otp_codes VALUES(2,NULL,'email','erdao246@gmail.com','570045','2025-11-01 08:08:37.042045',0,'2025-11-01 08:03:37','2025-11-01 08:03:37');
INSERT INTO otp_codes VALUES(3,NULL,'email','erdao246@gmail.com','240828','2025-11-01 08:09:09.010312',1,'2025-11-01 08:04:09','2025-11-01 08:05:04');
INSERT INTO otp_codes VALUES(4,1,'email','rogu.erdao.ui@phinmaed.com','528665','2025-11-01 11:45:24.067914',1,'2025-11-01 11:40:24','2025-11-01 11:41:38');
INSERT INTO otp_codes VALUES(5,NULL,'email','erdao246@gmail.com','123181','2025-11-02 13:00:41.992316',1,'2025-11-02 12:55:41','2025-11-02 12:56:36');
INSERT INTO otp_codes VALUES(6,NULL,'email','guerdao27@gmail.com','114574','2025-11-02 13:10:25.176053',1,'2025-11-02 13:05:25','2025-11-02 13:07:08');
CREATE TABLE incidents (
	id INTEGER NOT NULL, 
	"incidentType" VARCHAR(100) NOT NULL, 
	"subType" VARCHAR(100), 
	processed_location VARCHAR(200), 
	location VARCHAR(200) NOT NULL, 
	"incidentDescription" TEXT, 
	"incidentTime" VARCHAR(100) NOT NULL, 
	"contactInfo" VARCHAR(100) NOT NULL, 
	media TEXT, 
	created_at DATETIME, 
	is_trashed BOOLEAN, 
	status VARCHAR(20), 
	"isConscious" BOOLEAN, 
	"patientName" VARCHAR(100), 
	"patientAge" VARCHAR(10), 
	"patientGender" VARCHAR(10), 
	validated BOOLEAN, 
	"adminRemarks" TEXT, 
	user_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO incidents VALUES(1,'Others','','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359085,122.2693049','May na Patay diri sa banwa tungod sa iya kasingkasing need ko Inyo bulig ','9:51:02 PM','09455068102','/uploads/media_0_1762005065555.jpg','2025-11-01 13:51:06',0,'cancelled',NULL,NULL,NULL,NULL,0,NULL,1);
INSERT INTO incidents VALUES(2,'Others','','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359085,122.2693049','Sakit Akon dughan ','10:16:07 PM','09455068109','/uploads/media_0_1762006571115.jpg','2025-11-01 14:16:12',0,'cancelled',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(3,'Others','','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359384,122.2692991',replace('Sakit Akon dughan \n','\n',char(10)),'10:21:26 PM','09455068109','/uploads/media_0_1762006889301.jpg','2025-11-01 14:21:30',0,'cancelled',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(4,'Fire','House Fire','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359384,122.2692991','','10:21:51 PM','09455068109','/uploads/media_0_1762006915231.jpg','2025-11-01 14:21:57',0,'cancelled',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(5,'Fire','Chemical Fire','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359085,122.2693051','','10:44:50 PM','09455068109','/uploads/media_0_1762008295012.jpg','2025-11-01 14:44:56',0,'done',NULL,NULL,NULL,NULL,1,'Example report',3);
INSERT INTO incidents VALUES(6,'Theft','Burglary','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7360352,122.269104','','11:12:35 PM','09455068109','','2025-11-01 15:12:39',0,'alert',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(7,'Accident','Slip and Fall','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359631,122.2693668','','11:17:58 PM','09455068109','/uploads/344c5942-4dff-443e-a37a-a5bdb50546ca.webp','2025-11-01 15:18:03',0,'alert',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(8,'Others','','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359631,122.2693668','May sunog to sa balay ni donya','11:19:16 PM','09455068109','/uploads/1e7d53f4-5758-4315-910d-ef767c191b77.webp','2025-11-01 15:19:21',0,'alert',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(9,'Fire','Electrical Fire','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359079,122.2693054','','9:14:46 PM','09455068109','/uploads/f91aa530-667d-45ef-99d6-8fab372104fa.webp','2025-11-02 13:14:50',0,'alert',NULL,NULL,NULL,NULL,0,NULL,3);
INSERT INTO incidents VALUES(10,'Theft','Pickpocketing','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7358939,122.2692948','','11:06:20 PM','09455068102','/uploads/17790f4c-11ed-4d7f-a2eb-303d1d749f50.webp','2025-11-02 15:06:27',0,'alert',NULL,NULL,NULL,NULL,0,NULL,1);
INSERT INTO incidents VALUES(11,'Theft','Snatching','P7M8+WWH, Igbaras, Western Visayas, Philippines','10.7359079,122.2693054','','11:12:05 PM','09455068109','/uploads/729c917a-90d6-457a-9b12-568aadc58ae2.webp','2025-11-02 15:12:11',0,'alert',NULL,NULL,NULL,NULL,0,NULL,3);
CREATE TABLE role_requests (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	station_id INTEGER NOT NULL, 
	role_requested VARCHAR(20) NOT NULL, 
	id_card_front VARCHAR(200) NOT NULL, 
	id_card_back VARCHAR(200) NOT NULL, 
	selfie_with_id VARCHAR(200) NOT NULL, 
	status VARCHAR(20), 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(station_id) REFERENCES stations (id)
);
CREATE TABLE reports (
	id INTEGER NOT NULL, 
	incident_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	"contactInfo" VARCHAR(100) NOT NULL, 
	location VARCHAR(200) NOT NULL, 
	processed_location VARCHAR(200), 
	"incidentTime" VARCHAR(100) NOT NULL, 
	description TEXT, 
	media TEXT, 
	linked_incidents TEXT, 
	is_deleted BOOLEAN, 
	reported_at DATETIME, 
	"subType" VARCHAR(100), 
	"isConscious" BOOLEAN, 
	"patientName" VARCHAR(100), 
	"patientAge" VARCHAR(10), 
	"patientGender" VARCHAR(10), 
	PRIMARY KEY (id), 
	FOREIGN KEY(incident_id) REFERENCES incidents (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO reports VALUES(1,1,1,'09455068102','10.7359085,122.2693049','P7M8+WWH, Igbaras, Western Visayas, Philippines','9:51:02 PM','May na Patay diri sa banwa tungod sa iya kasingkasing need ko Inyo bulig ','/uploads/media_0_1762005065555.jpg',NULL,1,'2025-11-01 13:51:06','',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(2,2,3,'09455068109','10.7359085,122.2693049','P7M8+WWH, Igbaras, Western Visayas, Philippines','10:16:07 PM','Sakit Akon dughan ','/uploads/media_0_1762006571115.jpg',NULL,1,'2025-11-01 14:16:12','',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(3,3,3,'09455068109','10.7359384,122.2692991','P7M8+WWH, Igbaras, Western Visayas, Philippines','10:21:26 PM',replace('Sakit Akon dughan \n','\n',char(10)),'/uploads/media_0_1762006889301.jpg',NULL,1,'2025-11-01 14:21:30','',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(4,4,3,'09455068109','10.7359384,122.2692991','P7M8+WWH, Igbaras, Western Visayas, Philippines','10:21:51 PM','','/uploads/media_0_1762006915231.jpg',NULL,1,'2025-11-01 14:21:57','House Fire',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(5,5,3,'09455068109','10.7359085,122.2693051','P7M8+WWH, Igbaras, Western Visayas, Philippines','10:44:50 PM','','/uploads/media_0_1762008295012.jpg',NULL,0,'2025-11-01 14:44:56','Chemical Fire',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(6,6,3,'09455068109','10.7360352,122.269104','P7M8+WWH, Igbaras, Western Visayas, Philippines','11:12:35 PM','','',NULL,0,'2025-11-01 15:12:39','Burglary',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(7,7,3,'09455068109','10.7359631,122.2693668','P7M8+WWH, Igbaras, Western Visayas, Philippines','11:17:58 PM','','/uploads/344c5942-4dff-443e-a37a-a5bdb50546ca.webp',NULL,0,'2025-11-01 15:18:03','Slip and Fall',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(8,8,3,'09455068109','10.7359631,122.2693668','P7M8+WWH, Igbaras, Western Visayas, Philippines','11:19:16 PM','May sunog to sa balay ni donya','/uploads/1e7d53f4-5758-4315-910d-ef767c191b77.webp',NULL,0,'2025-11-01 15:19:21','',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(9,9,3,'09455068109','10.7359079,122.2693054','P7M8+WWH, Igbaras, Western Visayas, Philippines','9:14:46 PM','','/uploads/f91aa530-667d-45ef-99d6-8fab372104fa.webp',NULL,0,'2025-11-02 13:14:50','Electrical Fire',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(10,10,1,'09455068102','10.7358939,122.2692948','P7M8+WWH, Igbaras, Western Visayas, Philippines','11:06:20 PM','','/uploads/17790f4c-11ed-4d7f-a2eb-303d1d749f50.webp',NULL,0,'2025-11-02 15:06:27','Pickpocketing',NULL,NULL,NULL,NULL);
INSERT INTO reports VALUES(11,11,3,'09455068109','10.7359079,122.2693054','P7M8+WWH, Igbaras, Western Visayas, Philippines','11:12:05 PM','','/uploads/729c917a-90d6-457a-9b12-568aadc58ae2.webp',NULL,0,'2025-11-02 15:12:11','Snatching',NULL,NULL,NULL,NULL);
CREATE TABLE incident_stations (
	id INTEGER NOT NULL, 
	incident_id INTEGER NOT NULL, 
	station_id INTEGER NOT NULL, 
	status VARCHAR(20), 
	"acceptDecline" VARCHAR(20), 
	remarks TEXT, 
	PRIMARY KEY (id), 
	FOREIGN KEY(incident_id) REFERENCES incidents (id) ON DELETE CASCADE, 
	FOREIGN KEY(station_id) REFERENCES stations (id)
);
INSERT INTO incident_stations VALUES(2,5,2,'assigned','accepted','');
INSERT INTO incident_stations VALUES(3,5,6,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(4,5,7,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(5,5,8,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(6,6,1,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(7,6,4,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(8,7,1,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(9,7,4,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(10,7,6,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(11,7,7,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(12,7,8,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(13,8,2,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(14,9,2,'assigned','accepted','');
INSERT INTO incident_stations VALUES(15,9,6,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(16,9,7,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(17,9,8,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(18,10,1,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(19,10,4,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(20,11,1,'unassigned','none',NULL);
INSERT INTO incident_stations VALUES(21,11,4,'unassigned','none',NULL);
CREATE TABLE incident_responders (
	id INTEGER NOT NULL, 
	incident_id INTEGER NOT NULL, 
	responder_id INTEGER NOT NULL, 
	status VARCHAR(20), 
	assigned_at DATETIME, 
	completed_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(incident_id) REFERENCES incidents (id) ON DELETE CASCADE, 
	FOREIGN KEY(responder_id) REFERENCES users (id) ON DELETE CASCADE
);
INSERT INTO incident_responders VALUES(1,5,2,'done','2025-11-01 14:45:07',NULL,'2025-11-02 13:09:51');
INSERT INTO incident_responders VALUES(2,9,2,'alert','2025-11-02 13:14:59',NULL,'2025-11-02 13:14:59');
CREATE TABLE responder_assignments (
	id INTEGER NOT NULL, 
	responder_id INTEGER NOT NULL, 
	incident_id INTEGER NOT NULL, 
	assignment_status VARCHAR(20), 
	responder_status VARCHAR(20), 
	assigned_at DATETIME, 
	updated_at DATETIME, 
	unassigned_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(responder_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(incident_id) REFERENCES incidents (id) ON DELETE CASCADE
);
INSERT INTO responder_assignments VALUES(1,2,5,'done','completed','2025-11-01 14:45:24','2025-11-02 13:09:51','2025-11-02 13:09:51');
INSERT INTO responder_assignments VALUES(2,2,9,'assigned','alert','2025-11-02 13:14:59','2025-11-02 13:14:59',NULL);
COMMIT;
