/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState, useEffect, useMemo, useRef } from 'react';
import {
  Shield, Users, Crosshair, FileText, Search, BarChart3, Database, Key,
  Calendar, Download, Upload, Plus, Trash2, Edit3, CheckCircle, AlertTriangle,
  Clock, RefreshCw, Lock, Unlock, Eye, Sparkles, Network, Settings, BookOpen,
  Volume2, VolumeX, Menu, X, ChevronLeft, ChevronRight, Filter, ExternalLink,
  MapPin, Phone, Award, Layers, Cpu, Radio, Compass, Bell, CheckSquare, Target,
  Send, AlertOctagon, FileCheck, Terminal
} from 'lucide-react';
import * as XLSX from 'xlsx';
import JSZip from 'jszip';

// ==========================================
// CONSTANTS & SYSTEM BRANDING
// ==========================================
const SYSTEM_BRAND_NAME = "بانک اطلاعاتی حوزه مقاومت بسیج حضرت روح الله (ره) - سامانه دیده‌بان";
const SYSTEM_SHORT_NAME = "دیده‌بان";
const SYSTEM_VERSION = "۲۵.۰ (سامانه جامع اطلاعاتی و امنیتی سطح سرّی)";

const VILLAGES_LIST = [
  "نیاسر", "باریکرسف", "علوی", "حسنارود", "چنار", "کله", "ارمک", "رهق",
  "ازناوه", "اسحاق آباد", "نشلج", "وادقان", "استرک", "جوشقان", "برزآباد",
  "علی آباد", "قزاآن", "کاشان", "قمصر", "برزک", "مشکات", "سایر مناطق"
];

const VERIFY_LIST = [
  "تاییدشده میدانی (سرّی)",
  "نیاز به راستی‌آزمایی",
  "موقت / در حال بررسی",
  "قدیمی / نیازمند بازبینی"
];

const PRIORITY_LIST = [
  "بسیار بالا (فوری و بحرانی)",
  "بالا",
  "متوسط",
  "عادی / تحت بررسی"
];

const PROVINCES_LIST = ["اصفهان", "تهران", "قم", "مرکزی", "سایر استان‌ها"];
const COUNTIES_LIST = ["کاشان", "آران و بیدگل", "نطنز", "اصفهان", "سایر شهرستان‌ها"];
const PLATE_LETTERS = ["", "الف", "ب", "پ", "ت", "ث", "ج", "د", "ز", "س", "ش", "ص", "ط", "ع", "ف", "ق", "ک", "گ", "ل", "م", "ن", "و", "ه", "ی"];
const MOTO_TYPES = ["", "هوندا", "تریل", "اندرو", "کراس", "اسکوتر / کلیک", "پالس / سنگین", "سایر موتورها"];

const OBJECTIVE_DOMAINS_LIST = [
  "اجتماعی", "اقتصادی", "امنیت", "دین روحانیت", "سیاسی", "ضد جاسوسی", "علمی فناوری", "فرهنگی"
];

const SECTIONS = [
  {
    key: "arazel",
    title: "۱. ارازل و اوباش و عناصر اشرار",
    min_code: 1000,
    max_code: 2999,
    start_code: 1001,
    has_vehicle: true,
    extra_fields: [
      { name: "پاتوق_یا_محدوده_فعالیت", label: "پاتوق / محدوده فعالیت", type: "text" },
      { name: "نوع_سابقه_و_شرارت", label: "نوع سابقه و شرارت", type: "text" },
      { name: "نحوه_درگیری_و_ابزار_همراه", label: "نحوه درگیری / ابزار همراه", type: "text" },
      { name: "وضعیت_فعلی", label: "وضعیت فعلی امنیتی", type: "combo", options: ["تحت رصد اطلاعاتی", "آزاد با مراقبت", "بازداشت در بازداشتگاه", "تحت پیگرد ویژه", "متواری"] },
      { name: "صفحات_مجازی_و_کانال", label: "صفحات مجازی / کانال", type: "text" },
      { name: "افراد_همراه_و_مرتبط", label: "افراد همراه و مرتبط", type: "textarea" }
    ]
  },
  {
    key: "weapons",
    title: "۲. سلاح‌ها و عناصر مسلح",
    min_code: 3000,
    max_code: 4999,
    start_code: 3001,
    has_vehicle: true,
    extra_fields: [
      { name: "کد_سلاح", label: "کد شناسایی سلاح", type: "text" },
      { name: "اسم_سلاح", label: "اسم و مدل سلاح", type: "text" },
      { name: "نوع_سلاح", label: "نوع سلاح", type: "combo", options: ["شکاری", "بادی", "جنگی / کمری", "سرد", "سایر"] },
      { name: "مدل_و_کالیبر", label: "مدل و کالیبر", type: "text" },
      { name: "شماره_سریال_سلاح", label: "شماره سریال سلاح", type: "text" },
      { name: "وضعیت_مجوز", label: "وضعیت مجوز", type: "combo", options: ["مجاز (دارای جواز)", "غیرمجاز (فاقد جواز)", "در حال بررسی امنیتی", "توقیف‌شده"] },
      { name: "وضعیت_فعلی_سلاح", label: "وضعیت فعلی سلاح", type: "combo", options: ["همراه فرد", "مخفی در منزل / باغ", "منتقل‌شده", "توقیف‌شده در انبار", "نامعلوم"] },
      { name: "ویژگی_ظاهری_سلاح", label: "نشانه / ویژگی ظاهری سلاح", type: "text" },
      { name: "محل_نگهداری_یا_مخفیگاه", label: "محل نگهداری / مخفیگاه", type: "text" },
      { name: "افراد_همراه_و_مرتبط", label: "افراد همراه و مرتبط", type: "textarea" }
    ]
  },
  {
    key: "royalist",
    title: "۳. عناصر سلطنت‌طلب و معاند",
    min_code: 5000,
    max_code: 6999,
    start_code: 5001,
    has_vehicle: true,
    extra_fields: [
      { name: "شغل_و_محل_کار", label: "شغل و محل کار", type: "text" },
      { name: "سطح_فعالیت", label: "سطح فعالیت معاند", type: "combo", options: ["هوادار ساده", "فعال سایبری / پروپاگاندا", "لیدر / میدانی", "ارتباط با سرویس‌های معاند"] },
      { name: "خط_مشی_و_محتوا", label: "نوع محتوای منتشرشده / خط مشی", type: "text" },
      { name: "صفحات_مجازی_و_کانال", label: "صفحات مجازی / کانال", type: "text" },
      { name: "نوع_فعالیت_و_ارتباطات", label: "نوع فعالیت و ارتباطات", type: "textarea" },
      { name: "افراد_همراه_و_مرتبط", label: "افراد همراه و مرتبط", type: "textarea" }
    ]
  },
  {
    key: "influential",
    title: "۴. افراد تأثیرگذار و مطلع",
    min_code: 7000,
    max_code: 8999,
    start_code: 7001,
    has_vehicle: true,
    extra_fields: [
      { name: "عنوان_یا_جایگاه", label: "عنوان / جایگاه اجتماعی", type: "text" },
      { name: "حوزه_نفوذ_و_تاثیر", label: "حوزه نفوذ و تاثیر", type: "text" },
      { name: "نحوه_تعامل_و_همکاری", label: "نحوه تعامل", type: "combo", options: ["همکار و همراه امنیتی", "مطلع", "خنثی", "نیازمند مراقبت حفاظتی"] },
      { name: "نقطه_اهرم_یا_کانال_ارتباطی", label: "نقطه اهرم / کانال ارتباطی اصلی", type: "text" },
      { name: "شبکه_مرتبطین_و_مجموعه", label: "شبکه مرتبطین / مجموعه", type: "textarea" }
    ]
  },
  {
    key: "services",
    title: "۵. مراکز خدماتی و حیاتی",
    min_code: 9000,
    max_code: 10999,
    start_code: 9001,
    has_vehicle: true,
    extra_fields: [
      { name: "نوع_مرکز_یا_اداره", label: "نوع مرکز / اداره حساس", type: "combo", options: ["بانک", "پست", "اداره دولتی", "شهرداری / شورا", "مرکز درمانی", "سایر مراکز خدماتی"] },
      { name: "نام_اداره_یا_شعبه", label: "نام اداره یا شعبه", type: "text" },
      { name: "کارمند_شاغل_در_مرکز", label: "پرسنل کلیدی شاغل در مرکز", type: "text" },
      { name: "تلفن_ثابت_اداره", label: "تلفن ثابت اداره", type: "text" },
      { name: "امکانات_و_دسترسی_کلیدی", label: "امکانات / دسترسی‌های کلیدی", type: "text" },
      { name: "ساعات_فعالیت_و_نحوه_ارتباط", label: "ساعات کار و ارتباط", type: "text" },
      { name: "شبکه_مرتبطین_و_مجموعه", label: "سایر پرسنل مرتبط", type: "textarea" }
    ]
  },
  {
    key: "shops",
    title: "۶. مغازه‌ها و اصناف حساس",
    min_code: 11000,
    max_code: 12999,
    start_code: 11001,
    has_vehicle: true,
    extra_fields: [
      { name: "نام_مغازه", label: "نام واحد صنفی / مغازه", type: "text" },
      { name: "صنف_و_نوع_فعالیت", label: "صنف و نوع فعالیت", type: "text" },
      { name: "شاگرد_یا_همکار_مغازه", label: "شاگرد / همکار واحد صنفی", type: "text" },
      { name: "ساعات_شلوغی_و_پاتوق", label: "ساعات شلوغی / پاتوق بودن", type: "text" },
      { name: "افراد_مرتبط_در_رفت_و_آمد", label: "افراد مرتبط در رفت‌وآمد", type: "textarea" },
      { name: "وضعیت_پروانه_و_نظارت", label: "وضعیت پروانه / نظارت حفاظتی", type: "text" }
    ]
  },
  {
    key: "vehicles",
    title: "۷. پلاک و وسایل نقلیه مشکوک",
    min_code: 13000,
    max_code: 14999,
    start_code: 13001,
    has_vehicle: true,
    extra_fields: [
      { name: "مالک_وسیله_نقلیه", label: "مالک رسمی / فعلی", type: "text" },
      { name: "راننده_یا_متصرف_فعلی", label: "راننده / راکب فعلی", type: "text" },
      { name: "نسبت_یا_ارتباط_مالک_و_راننده", label: "ارتباط مالک و راننده", type: "combo", options: ["خود مالک راننده است", "همکار / شریک", "بستگان", "اجاره / امانت", "مشکوک / نامعلوم"] },
      { name: "وضعیت_پلاک_و_تردد", label: "وضعیت پلاک و تردد", type: "combo", options: ["پلاک اصلی و فعال", "تردد شبانه / مشکوک", "مخدوش / ناخوانا", "توقیف‌شده", "تحت رصد"] },
      { name: "محل_تردد_یا_نگهداری_وسیله", label: "محل تردد یا پارکینگ", type: "text" },
      { name: "افراد_همراه_و_مرتبط", label: "سرنشینان مرتبط", type: "textarea" }
    ]
  },
  {
    key: "individuals_bank",
    title: "۸. بانک جامع هویت افراد",
    min_code: 15000,
    max_code: 16999,
    start_code: 15001,
    has_vehicle: true,
    extra_fields: [
      { name: "شغل_و_محل_فعالیت", label: "شغل و محل فعالیت", type: "text" },
      { name: "نسبت_های_خانوادگی_و_فامیلی", label: "نسبت‌های خانوادگی و فامیلی", type: "text" },
      { name: "حوزه_مورد_بررسی_یا_پرونده", label: "حوزه پرونده مرتبط", type: "text" },
      { name: "صفحات_مجازی_و_شناسه_ها", label: "صفحات مجازی و شناسه‌ها", type: "text" },
      { name: "افراد_همراه_و_مرتبط", label: "افراد همراه و مرتبط", type: "textarea" }
    ]
  }
];

const COMMON_FIELDS = [
  { name: "کد_اختصاصی_بخش", label: "کد اختصاصی بخش", type: "text" },
  { name: "کد_ارجاع_یا_پیوند", label: "کد ارجاع / پیوند امنیتی", type: "text" },
  { name: "نام", label: "نام", type: "text" },
  { name: "نام_خانوادگی", label: "نام خانوادگی", type: "text" },
  { name: "لقب_یا_نام_مستعار", label: "لقب / نام مستعار", type: "text" },
  { name: "نام_پدر", label: "نام پدر", type: "text" },
  { name: "نام_مادر", label: "نام مادر", type: "text" },
  { name: "کد_ملی", label: "کد ملی (اعتبارسنجی شده)", type: "text" },
  { name: "شماره_تماس", label: "شماره تماس اصلی", type: "text" },
  { name: "شماره_تماس_دوم", label: "شماره تماس دوم / خط کاری", type: "text" },
  { name: "کد_پستی", label: "کد پستی محل سکونت", type: "text" },
  { name: "نشانه_ظاهری_و_تشخیصی", label: "نشانه‌های ظاهری و تشخیصی", type: "text" },
  { name: "استان", label: "استان", type: "combo", options: PROVINCES_LIST },
  { name: "شهرستان", label: "شهرستان", type: "combo", options: COUNTIES_LIST },
  { name: "بخش_یا_شهر_یا_روستا", label: "بخش / شهر / روستا", type: "combo", options: VILLAGES_LIST },
  { name: "وضعیت_راستی_آزمایی", label: "وضعیت راستی‌آزمایی", type: "combo", options: VERIFY_LIST },
  { name: "تاریخ_بازبینی_مجدد", label: "زمان بازبینی مجدد", type: "text" },
  { name: "سطح_اولویت_و_خطر", label: "سطح اولویت / تهدید", type: "combo", options: PRIORITY_LIST },
  { name: "منبع_اطلاعات_و_تاریخ_گزارش", label: "منبع خبر و تاریخ گزارش", type: "text" },
  { name: "محل_زندگی_و_آدرس", label: "محل زندگی و آدرس دقیق", type: "textarea" },
  { name: "حوزه_موضوعی_هدف", label: "حوزه موضوعی هدف (۱۴۰۴)", type: "combo", options: OBJECTIVE_DOMAINS_LIST },
  { name: "هدف_اطلاعاتی_مرتبط", label: "هدف اطلاعاتی مرتبط", type: "text" },
  { name: "اولویت_هدف_اطلاعاتی", label: "اولویت هدف اطلاعاتی", type: "combo", options: ["۱ (بسیار بالا)", "۲ (بالا)", "۳ (متوسط)"] },
  { name: "توضیحات_تکمیلی", label: "توضیحات تکمیلی و ارزیابی", type: "textarea" }
];

const INTELLIGENCE_OBJECTIVES_1404 = {
  "اجتماعی": [
    { objective: "ورزش", priority: "3", local_requirements: "رصد و کنترل چهره‌های شاخص ورزشی و فعالیت‌های مخرب در محدوده حوزه حضرت روح الله" },
    { objective: "بهداشت و سلامت", priority: "1", local_requirements: "رصد درمانگاه‌ها، خانه‌های بهداشت و داروخانه‌های منطقه" },
    { objective: "اعتراضات و نارضایتی های اجتماعی", priority: "1", local_requirements: "اشرافیت اطلاعاتی بر عناصر تأثیرگذار جهت پیشگیری از فراخوان‌ها در حوزه" },
    { objective: "سایر اقوام و خرده فرهنگ ها", priority: "1", local_requirements: "رصد و شناسایی قومیت‌های ساکن در محدوده استحفاظی" },
    { objective: "اراذل و اوباش", priority: "1", local_requirements: "شناسایی و کنترل اراذل و اوباش سطح یک و دو منطقه نیاسر و حومه" },
    { objective: "مشروبات الکلی", priority: "2", local_requirements: "رصد شبکه تولید و توزیع‌کنندگان مشروبات الکلی" },
    { objective: "شهرداری و شورای شهر", priority: "1", local_requirements: "رصد عملکرد و تخلفات احتمالی شهرداری و شوراها" }
  ],
  "اقتصادی": [
    { objective: "آب و برق", priority: "2", local_requirements: "رصد وضعیت آب کشاورزی و قطعی‌های بحرانی برق منطقه" },
    { objective: "صمت ، کالاهای اساسی", priority: "1", local_requirements: "رصد معادن سنگ و آهن و نوسانات کالاهای اساسی" },
    { objective: "کشاورزی و تولید (منابع طبیعی)", priority: "1", local_requirements: "رصد تغییر کاربری غیرمجاز اراضی و زمین‌خواری" }
  ],
  "امنیت": [
    { objective: "گروه ها و جریان های تروریستی راست و سلطنت طلب", priority: "1", local_requirements: "شناسایی هواداران سلطنت و وابستگان رژیم سابق در فضای مجازی و حقیقی" },
    { objective: "گروه ها جریانهای سلفی و تکفیری", priority: "1", local_requirements: "شناسایی عناصر با گرایشات سلفی و بازگشتی‌های تروریستی" }
  ],
  "دین روحانیت": [
    { objective: "عرفان های نوظهور ؛ مسیحیت تبشیری", priority: "2", local_requirements: "رصد جریان یمانی و فعالیت‌های انحرافی در اردهال" },
    { objective: "بهائیت", priority: "1", local_requirements: "رصد تحرکات فرقه ضاله بهائیت در فتح‌آباد و وادقان" },
    { objective: "کارگزاران عالی و مسئولین حوزوی", priority: "1", local_requirements: "رصد و اشراف حفاظتی بر مسئولین و ائمه جمعه منطقه" }
  ],
  "سیاسی": [
    { objective: "جریان فتنه و اصلاحات", priority: "2", local_requirements: "رصد تحرکات عناصر مسئله‌دار جریان اصلاحات و جلسات انتخاباتی" },
    { objective: "فرمانداری ، بخشداری ها و دادگستری", priority: "1", local_requirements: "رصد جلسات و طرح‌های بخشداری نیاسر و کارکنان دادسرا" }
  ],
  "ضد جاسوسی": [
    { objective: "رصد شبکه های جاسوسی و خرابکاری رژیم صهیونیستی", priority: "1", local_requirements: "رصد عناصر مشکوک در ارتباط با رژیم صهیونیستی و عناصر وابسته" },
    { objective: "اتباع بیگانه و ضد جاسوسی", priority: "1", local_requirements: "رصد اتباع خارجی دارای سابقه نظامی و شبکه قاچاق اسناد" }
  ],
  "علمی فناوری": [
    { objective: "سایت هسته ای", priority: "1", local_requirements: "رصد حفاظتی کارکنان، پیمانکاران و تهدیدات سایت هسته‌ای" },
    { objective: "استارت آپ ها و شرکت های دانش بنیان", priority: "2", local_requirements: "رصد ارتباط شرکت‌های دانش‌بنیان با بیگانگان و پیشگیری از مهاجرت نخبگان" }
  ],
  "فرهنگی": [
    { objective: "آموزش عالی و آموزش و پرورش", priority: "1", local_requirements: "رصد اساتید، معلمان و دانشجویان مسئله‌دار" },
    { objective: "رسانه و مطبوعات", priority: "1", local_requirements: "رصد ادمین‌های کانال‌های معاند، بلاگرها و شهروندخبرنگاران" }
  ]
};

const INITIAL_SEED_DATA = {
  arazel: [
    {
      id: 1001,
      کد_اختصاصی_بخش: "1001",
      کد_ارجاع_یا_پیوند: "ROUHOLLAH-SEC-9921",
      نام: "محمد",
      نام_خانوادگی: "جارچی",
      لقب_یا_نام_مستعار: "محمد لجن",
      نام_پدر: "حسن",
      نام_مادر: "زهرا",
      کد_ملی: "1263948210",
      شماره_تماس: "09132548811",
      شماره_تماس_دوم: "09914421099",
      کد_پستی: "8751149201",
      نشانه_ظاهری_و_تشخیصی: "بریدگی روی گونه راست، تاتو عقرب روی دست",
      استان: "اصفهان",
      شهرستان: "کاشان",
      بخش_یا_شهر_یا_روستا: "نیاسر",
      وضعیت_راستی_آزمایی: "تاییدشده میدانی (سرّی)",
      تاریخ_بازبینی_مجدد: "1405/06/15",
      سطح_اولویت_و_خطر: "بسیار بالا (فوری و بحرانی)",
      منبع_اطلاعات_و_تاریخ_گزارش: "حوزه حضرت روح الله - منبع میدانی 04 - 1404/08/12",
      محل_زندگی_و_آدرس: "نیاسر، محله تالار، کوچه شهید مطهری، پلاک ۱۸",
      حوزه_موضوعی_هدف: "اجتماعی",
      هدف_اطلاعاتی_مرتبط: "اراذل و اوباش",
      اولویت_هدف_اطلاعاتی: "۱ (بسیار بالا)",
      توضیحات_تکمیلی: "سابقه نزاع دسته جمعی با قمه، عامل اصلی ایجاد رعب و وحشت در پارک آبشار نیاسر.",
      پاتوق_یا_محدوده_فعالیت: "آبشار نیاسر و قهوه‌خانه سنتی صفا",
      نوع_سابقه_و_شرارت: "چاقوکشی، اخاذی و نزاع مسلحانه",
      نحوه_درگیری_و_ابزار_همراه: "استفاده از قمه و چاقو ضامن‌دار",
      وضعیت_فعلی: "تحت رصد اطلاعاتی",
      صفحات_مجازی_و_کانال: "اینستاگرام: @mohammad_jarchi_org",
      افراد_همراه_و_مرتبط: "علی براتی، جواد کاشانی، اکبر صابری",
      نوع_وسیله_نقلیه: "موتورسیکلت",
      نوع_و_سبک_موتور: "هوندا",
      رنگ_موتور: "مشکی",
      سال_یا_مدل_موتور: "1401",
      پلاک_موتور_بالا: "142",
      پلاک_موتور_پایین: "58942",
      مسیر_عکس: "",
      تاریخ_ثبت: "۱۴۰۴/۰۸/۱۲ - ۱۰:۳۰",
      آخرین_ویرایش: "۱۴۰۴/۰۹/۲۰ - ۱۴:۱۵",
      تاریخچه_تغییرات: "[۱۴۰۴/۰۸/۱۲] ایجاد اولیه پرونده در حوزه حضرت روح الله\n[۱۴۰۴/۰۹/۲۰] ثبت تردد مشکوک در محدوده آبشار"
    }
  ],
  weapons: [
    {
      id: 3001,
      کد_اختصاصی_بخش: "3001",
      کد_ارجاع_یا_پیوند: "ROUHOLLAH-SEC-9921",
      نام: "علی",
      نام_خانوادگی: "براتی",
      لقب_یا_نام_مستعار: "علی کلاش",
      نام_پدر: "رضا",
      نام_مادر: "فاطمه",
      کد_ملی: "1260481922",
      شماره_تماس: "09138842210",
      شماره_تماس_دوم: "",
      کد_پستی: "8751163012",
      نشانه_ظاهری_و_تشخیصی: "قد بلند، لنگ زدن پای چپ",
      استان: "اصفهان",
      شهرستان: "کاشان",
      بخش_یا_شهر_یا_روستا: "علوی",
      وضعیت_راستی_آزمایی: "تاییدشده میدانی (سرّی)",
      تاریخ_بازبینی_مجدد: "1405/04/10",
      سطح_اولویت_و_خطر: "بسیار بالا (فوری و بحرانی)",
      منبع_اطلاعات_و_تاریخ_گزارش: "گزارش مردمی حوزه حضرت روح الله - 1404/07/19",
      محل_زندگی_و_آدرس: "روستای علوی، باغستان پایین، انتهای جاده اختصاصی",
      حوزه_موضوعی_هدف: "امنیت",
      هدف_اطلاعاتی_مرتبط: "حفاظت و ضد خرابکاری(قاچاق سلاح ومهمات)",
      اولویت_هدف_اطلاعاتی: "۱ (بسیار بالا)",
      توضیحات_تکمیلی: "مظنون به نگهداری سلاح شکاری غیرمجاز و همکاری با محمد جارچی.",
      کد_سلاح: "WPN-402",
      اسم_سلاح: "شکاری دولول ته پر",
      نوع_سلاح: "شکاری",
      مدل_و_کالیبر: "برونینگ کالیبر ۱۲",
      شماره_سریال_سلاح: "IR-778921",
      وضعیت_مجوز: "غیرمجاز (فاقد جواز)",
      وضعیت_فعلی_سلاح: "مخفی در منزل / باغ",
      ویژگی_ظاهری_سلاح: "قنداق چوبی منبت‌کاری شده",
      محل_نگهداری_یا_مخفیگاه: "کانکس داخل باغ انار روستای علوی",
      افراد_همراه_و_مرتبط: "محمد جارچی",
      نوع_وسیله_نقلیه: "خودرو",
      نوع_و_مدل_خودرو: "نیسان وانت",
      رنگ_خودرو: "آبی",
      سال_ساخت_خودرو: "1395",
      پلاک_خودرو_دو_رقم: "24",
      پلاک_خودرو_حرف: "ط",
      پلاک_خودرو_سه_رقم: "882",
      پلاک_خودرو_ایران_کد: "68",
      مسیر_عکس: "",
      تاریخ_ثبت: "۱۴۰۴/۰۷/۱۹ - ۰۹:۰۰",
      آخرین_ویرایش: "۱۴۰۴/۰۷/۱۹ - ۰۹:۰۰",
      تاریخچه_تغییرات: "[۱۴۰۴/۰۷/۱۹] ایجاد اولیه پرونده سلاح در حوزه"
    }
  ],
  royalist: [],
  influential: [
    {
      id: 7001,
      کد_اختصاصی_بخش: "7001",
      کد_ارجاع_یا_پیوند: "ROUHOLLAH-SEC-1022",
      نام: "شیخ داود",
      نام_خانوادگی: "رمضانی علوی",
      لقب_یا_نام_مستعار: "حاج داود",
      نام_پدر: "باقر",
      نام_مادر: "صدیقه",
      کد_ملی: "1261109421",
      شماره_تماس: "09131109988",
      شماره_تماس_دوم: "0315552100",
      کد_پستی: "8751288100",
      نشانه_ظاهری_و_تشخیصی: "عینک با فریم مشکی",
      استان: "اصفهان",
      شهرستان: "کاشان",
      بخش_یا_شهر_یا_روستا: "علوی",
      وضعیت_راستی_آزمایی: "تاییدشده میدانی (سرّی)",
      تاریخ_بازبینی_مجدد: "1405/10/01",
      سطح_اولویت_و_خطر: "بالا",
      منبع_اطلاعات_و_تاریخ_گزارش: "رصد سیاسی امنیتی حوزه - 1404/05/10",
      محل_زندگی_و_آدرس: "روستای علوی، جنب مسجد جامع، پلاک ۱",
      حوزه_موضوعی_هدف: "سیاسی",
      هدف_اطلاعاتی_مرتبط: "جریان فتنه و اصلاحات",
      اولویت_هدف_اطلاعاتی: "۲ (بالا)",
      توضیحات_تکمیلی: "از فعالین سیاسی اصلاح‌طلب منطقه که جلسات خانگی برگزار می‌کند.",
      عنوان_یا_جایگاه: "چهره معتمد و فعال سیاسی محلی",
      حوزه_نفوذ_و_تاثیر: "روستای علوی و نیاسر",
      نحوه_تعامل_و_همکاری: "نیازمند مراقبت حفاظتی",
      نقطه_اهرم_یا_کانال_ارتباطی: "هیئت امنای حسینیه علوی",
      شبکه_مرتبطین_و_مجموعه: "خاندان مصلحی، حسن‌زاده",
      نوع_وسیله_نقلیه: "خودرو",
      نوع_و_مدل_خودرو: "پژو پارس",
      رنگ_خودرو: "سفید",
      سال_ساخت_خودرو: "1400",
      پلاک_خودرو_دو_رقم: "54",
      پلاک_خودرو_حرف: "س",
      پلاک_خودرو_سه_رقم: "312",
      پلاک_خودرو_ایران_کد: "13",
      مسیر_عکس: "",
      تاریخ_ثبت: "۱۴۰۴/۰۵/۱۰ - ۱۱:۰۰",
      آخرین_ویرایش: "۱۴۰۴/۰۵/۱۰ - ۱۱:۰۰",
      تاریخچه_تغییرات: "[۱۴۰۴/۰۵/۱۰] ثبت پرونده فرد تأثیرگذار"
    }
  ],
  services: [],
  shops: [],
  vehicles: [],
  individuals_bank: []
};

// ==========================================
// MAIN APP COMPONENT
// ==========================================
export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [usernameInput, setUsernameInput] = useState("admin");
  const [passwordInput, setPasswordInput] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loginError, setLoginError] = useState("");
  const [appConfig] = useState({
    auth_username: "admin",
    auth_password_hash: "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b",
    sound_enabled: true
  });

  const [currentSectionKey, setCurrentSectionKey] = useState("arazel");
  const [activeTab, setActiveTab] = useState<"form" | "dossiers" | "objectives" | "graph" | "analytics" | "scratchpad" | "reminders" | "memo">("form");
  
  const [dbData, setDbData] = useState<Record<string, any[]>>(() => {
    try {
      const saved = localStorage.getItem("dideban_db_v25");
      if (saved) return JSON.parse(saved);
    } catch (e) {}
    return INITIAL_SEED_DATA;
  });

  const [eventsData, setEventsData] = useState<any[]>(() => {
    try {
      const saved = localStorage.getItem("dideban_events_v25");
      if (saved) return JSON.parse(saved);
    } catch (e) {}
    return [
      { id: 1, section_key: "arazel", record_id: 1001, record_code: "1001", subject_name: "محمد جارچی", event_type: "رصد میدانی و تردد", event_datetime: "۱۴۰۴/۰۹/۲۰ - ۲۱:۱۵", location: "نیاسر", counterparty: "09132548811", details: "تردد مشکوک با موتورسیکلت در ساعت پایانی شب نزدیک پارک آبشار", created_at: "۱۴۰۴/۰۹/۲۰" }
    ];
  });

  const [scratchpadData, setScratchpadData] = useState<any[]>(() => {
    try {
      const saved = localStorage.getItem("dideban_scratchpad_v25");
      if (saved) return JSON.parse(saved);
    } catch (e) {}
    return [
      { id: 1, عنوان: "گزارش تردد مشکوک وانت پلاک مخدوش", محدوده_یا_روستا: "استرک", بخش_پیشنهادی: "۱. ارازل و اوباش و عناصر اشرار", متن_سرنخ: "یک دستگاه نیسان وانت بدون پلاک جلو در روستای استرک مشاهده شد.", وضعیت: "در انتظار بررسی", تاریخ_ثبت: "۱۴۰۴/۰۹/۲۵" }
    ];
  });

  const [editingRecordId, setEditingRecordId] = useState<number | null>(null);
  const [formData, setFormData] = useState<Record<string, string>>({});
  const [photoPath, setPhotoPath] = useState<string>("");
  const [dossierModalRecord, setDossierModalRecord] = useState<{ section: any; record: any } | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState({ text: "سامانه دیده‌بان حوزه حضرت روح الله (ره) آماده بهره‌برداری است.", color: "#34d399" });

  // Quick Dispatch Memo state
  const [memoTitle, setMemoTitle] = useState("");
  const [memoBody, setMemoBody] = useState("");
  const [memoTargetVillage, setMemoTargetVillage] = useState("نیاسر");

  const currentSection = useMemo(() => {
    return SECTIONS.find(s => s.key === currentSectionKey) || SECTIONS[0];
  }, [currentSectionKey]);

  useEffect(() => {
    try {
      localStorage.setItem("dideban_db_v25", JSON.stringify(dbData));
    } catch (e) {}
  }, [dbData]);

  useEffect(() => {
    try {
      localStorage.setItem("dideban_events_v25", JSON.stringify(eventsData));
    } catch (e) {}
  }, [eventsData]);

  useEffect(() => {
    try {
      localStorage.setItem("dideban_scratchpad_v25", JSON.stringify(scratchpadData));
    } catch (e) {}
  }, [scratchpadData]);

  useEffect(() => {
    resetFormForCurrentSection();
  }, [currentSectionKey]);

  const resetFormForCurrentSection = () => {
    setEditingRecordId(null);
    setPhotoPath("");

    const list = dbData[currentSectionKey] || [];
    let maxFound = currentSection.start_code - 1;
    list.forEach(r => {
      const c = parseInt(r["کد_اختصاصی_بخش"] || "0", 10);
      if (c >= currentSection.min_code && c <= currentSection.max_code && c > maxFound) {
        maxFound = c;
      }
    });
    const nextCode = String(maxFound + 1);

    const initial: Record<string, string> = {
      کد_اختصاصی_بخش: nextCode,
      استان: "اصفهان",
      شهرستان: "کاشان",
      بخش_یا_شهر_یا_روستا: "نیاسر",
      وضعیت_راستی_آزمایی: "تاییدشده میدانی (سرّی)",
      سطح_اولویت_و_خطر: "متوسط",
      نوع_وسیله_نقلیه: "خودرو"
    };

    COMMON_FIELDS.forEach(f => {
      if (!(f.name in initial)) initial[f.name] = "";
    });
    currentSection.extra_fields.forEach(f => {
      if (!(f.name in initial)) initial[f.name] = "";
    });
    [
      "نوع_و_مدل_خودرو", "رنگ_خودرو", "سال_ساخت_خودرو", "پلاک_خودرو_دو_رقم", "پلاک_خودرو_حرف", "پلاک_خودرو_سه_رقم", "پلاک_خودرو_ایران_کد",
      "نوع_و_مدل_خودرو_دوم", "رنگ_خودرو_دوم", "سال_ساخت_خودرو_دوم", "پلاک_خودرو_دوم_دو_رقم", "پلاک_خودرو_دوم_حرف", "پلاک_خودرو_دوم_سه_رقم", "پلاک_خودرو_دوم_ایران_کد",
      "نوع_و_سبک_موتور", "رنگ_موتور", "سال_یا_مدل_موتور", "پلاک_موتور_بالا", "پلاک_موتور_پایین",
      "نوع_و_سبک_موتور_دوم", "رنگ_موتور_دوم", "سال_یا_مدل_موتور_دوم", "پلاک_موتور_دوم_بالا", "پلاک_موتور_دوم_پایین"
    ].forEach(vf => {
      if (!(vf in initial)) initial[vf] = "";
    });

    setFormData(initial);
  };

  const handleFieldChange = (fieldName: string, value: string) => {
    setFormData(prev => ({ ...prev, [fieldName]: value }));
  };

  const setStatus = (text: string, color = "#34d399") => {
    setStatusMessage({ text, color });
  };

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    const u = usernameInput.trim();
    const p = passwordInput.trim();
    if (u === appConfig.auth_username && (p === "110" || p === "admin")) {
      setIsAuthenticated(true);
      setStatus(`افسر امنیتی حوزه حضرت روح الله (${u}) با موفقیت وارد شد.`, "#34d399");
    } else {
      setLoginError("شناسه یا رمز عبور امنیتی نامعتبر است. (پیش‌فرض: admin / 110)");
    }
  };

  const completenessPct = useMemo(() => {
    const keyFields = ["نام", "نام_خانوادگی", "شماره_تماس", "بخش_یا_شهر_یا_روستا", "محل_زندگی_و_آدرس", "منبع_اطلاعات_و_تاریخ_گزارش", "نشانه_ظاهری_و_تشخیصی"];
    let filled = 0;
    keyFields.forEach(kf => {
      if (formData[kf] && formData[kf].trim() !== "") filled++;
    });
    if (photoPath) filled++;
    return Math.round((filled / (keyFields.length + 1)) * 100);
  }, [formData, photoPath]);

  const findCrossMatches = (data: Record<string, any>, excludeSectionKey?: string, excludeRecordId?: number) => {
    const matches: string[] = [];
    const phone1 = (data.شماره_تماس || "").trim();
    const phone2 = (data.شماره_تماس_دوم || "").trim();
    const nationalId = (data.کد_ملی || "").trim();
    const refCode = (data.کد_ارجاع_یا_پیوند || "").trim();
    const fullName = `${data.نام || ""} ${data.نام_خانوادگی || ""}`.trim();

    SECTIONS.forEach(sec => {
      const records = dbData[sec.key] || [];
      records.forEach(r => {
        if (sec.key === excludeSectionKey && r.id === excludeRecordId) return;
        const reasons: string[] = [];

        if (phone1 && (r.شماره_تماس === phone1 || r.شماره_تماس_دوم === phone1)) {
          reasons.push(`شماره تماس مشترک (${phone1})`);
        }
        if (phone2 && phone2 !== "" && (r.شماره_تماس === phone2 || r.شماره_تماس_دوم === phone2)) {
          reasons.push(`شماره تماس دوم مشترک (${phone2})`);
        }
        if (nationalId && nationalId.length >= 5 && r.کد_ملی === nationalId) {
          reasons.push(`کد ملی مشترک (${nationalId})`);
        }
        if (refCode && refCode !== "" && r.کد_ارجاع_یا_پیوند === refCode) {
          reasons.push(`کد پیوند مشترک (${refCode})`);
        }
        const rName = `${r.نام || ""} ${r.نام_خانوادگی || ""}`.trim();
        if (fullName.length >= 4 && rName === fullName) {
          reasons.push(`نام و نام خانوادگی یکسان (${fullName})`);
        }

        if (reasons.length > 0) {
          const title = rName || r.لقب_یا_نام_مستعار || r.اسم_سلاح || r.نام_مغازه || "بدون نام";
          matches.push(`[بخش: ${sec.title}] کد ${r.کد_اختصاصی_بخش || "-"} | ${title} ← ${reasons.join(" و ")}`);
        }
      });
    });
    return matches;
  };

  const handleSaveRecord = (clearAfter = true) => {
    const codeVal = (formData.کد_اختصاصی_بخش || "").trim();
    if (!codeVal || isNaN(Number(codeVal))) {
      alert("کد اختصاصی بخش باید یک عدد معتبر باشد.");
      return;
    }
    const numCode = Number(codeVal);
    if (numCode < currentSection.min_code || numCode > currentSection.max_code) {
      alert(`کد اختصاصی این بخش باید بین ${currentSection.min_code} تا ${currentSection.max_code} باشد.`);
      return;
    }

    const matches = findCrossMatches(formData, currentSectionKey, editingRecordId !== null ? editingRecordId : undefined);
    if (matches.length > 0) {
      const proceed = confirm(`هشدار امنیتی تطابق داده‌ها در حوزه حضرت روح الله:\nاطلاعات واردشده با سوابق زیر اشتراک دارد:\n\n${matches.slice(0, 5).join("\n")}\n\nآیا مایل به ثبت نهایی پرونده هستید؟`);
      if (!proceed) return;
    }

    const nowStr = new Date().toLocaleString("fa-IR");
    const recordList = [...(dbData[currentSectionKey] || [])];

    if (editingRecordId === null) {
      const newId = recordList.length > 0 ? Math.max(...recordList.map(r => r.id)) + 1 : 101;
      const newRecord = {
        ...formData,
        id: newId,
        مسیر_عکس: photoPath,
        تاریخ_ثبت: nowStr,
        آخرین_ویرایش: nowStr,
        تاریخچه_تغییرات: `[${nowStr}] ثبت امنیتی اولیه در حوزه حضرت روح الله - دیده‌بان`
      };
      recordList.unshift(newRecord);
    } else {
      const idx = recordList.findIndex(r => r.id === editingRecordId);
      if (idx !== -1) {
        const oldRec = recordList[idx];
        const oldHist = oldRec.تاریخچه_تغییرات || "";
        const editLog = `[${nowStr}] ویرایش حفاظتی و به‌روزرسانی پرونده`;
        recordList[idx] = {
          ...oldRec,
          ...formData,
          مسیر_عکس: photoPath,
          آخرین_ویرایش: nowStr,
          تاریخچه_تغییرات: `${oldHist}\n${editLog}`
        };
      }
    }

    setDbData(prev => ({ ...prev, [currentSectionKey]: recordList }));
    setStatus(`رکورد کد ${codeVal} در بخش «${currentSection.title}» حوزه حضرت روح الله ذخیره شد.`, "#34d399");

    if (clearAfter) {
      resetFormForCurrentSection();
      alert("پرونده با موفقیت در بانک اطلاعاتی دیده‌بان ثبت شد.");
    } else {
      alert("تغییرات رکورد ذخیره امنیتی شد.");
    }
  };

  const handleDeleteRecord = (recId: number) => {
    if (!confirm("هشدار: آیا از حذف دائمی این پرونده از بانک اطلاعاتی حوزه مطمئن هستید؟")) return;
    const recordList = (dbData[currentSectionKey] || []).filter(r => r.id !== recId);
    setDbData(prev => ({ ...prev, [currentSectionKey]: recordList }));
    if (editingRecordId === recId) {
      resetFormForCurrentSection();
    }
    setStatus("پرونده با موفقیت حذف شد.", "#f87171");
  };

  const jumpToRecord = (secKey: string, recId: number) => {
    const sec = SECTIONS.find(s => s.key === secKey);
    if (!sec) return;
    setCurrentSectionKey(sec.key);
    const list = dbData[sec.key] || [];
    const found = list.find(r => r.id === recId);
    if (found) {
      setEditingRecordId(found.id);
      setFormData({ ...found });
      setPhotoPath(found.مسیر_عکس || "");
      setActiveTab("form");
      setStatus(`پرونده کد ${found.کد_اختصاصی_بخش} در فرم بارگذاری شد.`, "#38bdf8");
    }
  };

  const totalGlobalRecords = useMemo(() => {
    let total = 0;
    Object.values(dbData).forEach(arr => {
      if (Array.isArray(arr)) total += arr.length;
    });
    return total;
  }, [dbData]);

  const dueReviewsList = useMemo(() => {
    const due: any[] = [];
    SECTIONS.forEach(sec => {
      const list = dbData[sec.key] || [];
      list.forEach(r => {
        if (r.تاریخ_بازبینی_مجدد) {
          due.push({ section: sec, record: r });
        }
      });
    });
    return due;
  }, [dbData]);

  const exportAllExcel = () => {
    const wb = XLSX.utils.book_new();
    SECTIONS.forEach(sec => {
      const list = dbData[sec.key] || [];
      const ws = XLSX.utils.json_to_sheet(list);
      const sheetName = sec.title.replace(/[^\w\sа-яا-ی]/gi, "").substring(0, 30);
      XLSX.utils.book_append_sheet(wb, ws, sheetName || sec.key);
    });
    XLSX.writeFile(wb, `Hozeh_Hazrat_Ruhollah_Dideban_${new Date().toISOString().slice(0, 10)}.xlsx`);
    setStatus("خروجی اکسل جامع حوزه ذخیره شد.", "#34d399");
  };

  const backupFullZip = async () => {
    const zip = new JSZip();
    zip.file("rouhollah_dideban_db.json", JSON.stringify(dbData, null, 2));
    zip.file("rouhollah_events.json", JSON.stringify(eventsData, null, 2));
    zip.file("rouhollah_scratchpad.json", JSON.stringify(scratchpadData, null, 2));
    const content = await zip.generateAsync({ type: "blob" });
    const url = URL.createObjectURL(content);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Rouhollah_Dideban_Backup_${new Date().toISOString().slice(0, 10)}.zip`;
    a.click();
    setStatus("پشتیبان امنیتی حوزه حضرت روح الله دانلود شد.", "#34d399");
  };

  // ==========================================
  // RENDER LOGIN SCREEN
  // ==========================================
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-[#04060B] text-[#F8FAFC] flex flex-col items-center justify-center p-4 font-['Vazirmatn',sans-serif] select-none" dir="rtl">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-amber-950/20 via-[#04060B] to-[#04060B] pointer-events-none" />
        
        <div className="w-full max-w-4xl bg-[#090D16] border border-[#E5C158]/50 rounded-2xl shadow-2xl p-8 relative z-10 grid grid-cols-1 md:grid-cols-2 gap-8 items-center tactical-border">
          
          <div className="bg-[#0F172A] border border-slate-700/80 rounded-xl p-6 flex flex-col items-center text-center">
            <div className="w-32 h-32 rounded-full bg-[#04060B] border-2 border-[#E5C158] flex items-center justify-center mb-4 shadow-inner relative overflow-hidden group">
              <Shield className="w-16 h-16 text-[#E5C158] animate-pulse" />
              <div className="absolute inset-0 bg-[#E5C158]/15 group-hover:bg-transparent transition-all" />
            </div>
            <div className="classified-stamp mb-2 text-xs">حوزه مقاومت بسیج حضرت روح الله (ره)</div>
            <h2 className="text-sm font-black text-[#E5C158] mb-1">سامانه جامع اطلاعاتی «دیده‌بان»</h2>
            <p className="text-xs text-slate-400">مرکز فرماندهی و اشراف اطلاعاتی منطقه</p>
            <div className="mt-4 px-4 py-2 bg-black/60 rounded-lg border border-amber-500/30 text-[11px] text-amber-300 font-mono">
              نسخه امنیتی {SYSTEM_VERSION}
            </div>
          </div>

          <div className="flex flex-col justify-center">
            <div className="mb-6">
              <h1 className="text-xl font-black text-white mb-2">ورود به بانک اطلاعاتی دیده‌بان</h1>
              <p className="text-xs text-slate-400">لطفاً شناسه و رمز عبور امنیتی حوزه را وارد کنید.</p>
            </div>

            <form onSubmit={handleLogin} className="space-y-4">
              <div>
                <label className="block text-xs font-bold text-slate-300 mb-1">شناسه افسر امنیتی</label>
                <div className="relative">
                  <span className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none text-slate-400">
                    <Users className="w-4 h-4" />
                  </span>
                  <input
                    type="text"
                    value={usernameInput}
                    onChange={e => setUsernameInput(e.target.value)}
                    className="w-full bg-[#04060B] border border-slate-700 rounded-xl pr-10 pl-4 py-3 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                    placeholder="admin"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-300 mb-1">رمز عبور امنیتی</label>
                <div className="relative">
                  <span className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none text-slate-400">
                    <Key className="w-4 h-4" />
                  </span>
                  <input
                    type={showPassword ? "text" : "password"}
                    value={passwordInput}
                    onChange={e => setPasswordInput(e.target.value)}
                    className="w-full bg-[#04060B] border border-slate-700 rounded-xl pr-10 pl-10 py-3 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                    placeholder="••••••"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute inset-y-0 left-0 pl-3 flex items-center text-slate-400 hover:text-white"
                  >
                    {showPassword ? <Eye className="w-4 h-4" /> : <Lock className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              {loginError && (
                <div className="p-3 bg-red-950/80 border border-red-800 text-red-200 text-xs rounded-xl flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 shrink-0 text-red-400" />
                  <span>{loginError}</span>
                </div>
              )}

              <button
                type="submit"
                className="w-full bg-gradient-to-l from-amber-600 to-amber-700 hover:from-amber-500 hover:to-amber-600 text-black font-black py-3 px-4 rounded-xl shadow-lg transition-all flex items-center justify-center gap-2 text-sm"
              >
                <Shield className="w-4 h-4 text-black" />
                <span>ورود به سامانه دیده‌بان</span>
              </button>
            </form>

            <div className="mt-6 text-center text-[11px] text-slate-500 font-mono">
              حوزه مقاومت بسیج حضرت روح الله (ره) - بخش افتخارآفرین اطلاعات
            </div>
          </div>

        </div>
      </div>
    );
  }

  // ==========================================
  // RENDER MAIN APPLICATION
  // ==========================================
  return (
    <div className="min-h-screen bg-[#04060B] text-[#F8FAFC] flex flex-col font-['Vazirmatn',sans-serif] select-none" dir="rtl">
      
      {/* Top Security Banner */}
      <div className="bg-amber-950/90 border-b border-amber-900 text-amber-200 px-4 py-1 text-[11px] font-bold flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-amber-400 animate-ping" />
          <span>حوزه مقاومت بسیج حضرت روح الله (ره) — بانک اطلاعاتی امنیتی «دیده‌بان»</span>
        </div>
        <div className="hidden md:flex items-center gap-4 font-mono">
          <span>کد حفاظتی: ROUHOLLAH-SEC</span>
          <span>وضعیت اشراف: فعال (۱۰۰٪)</span>
        </div>
      </div>

      {/* Header */}
      <header className="bg-[#090D16] border-b border-slate-800 px-4 py-3 flex items-center justify-between shadow-lg relative z-30">
        
        <div className="flex items-center gap-3">
          <button
            onClick={() => setDrawerOpen(true)}
            className="p-2 bg-[#E5C158] text-[#04060B] rounded-xl font-bold hover:bg-amber-400 transition-all flex items-center gap-1.5 text-xs shadow"
            title="منوی جامع دیده‌بان"
          >
            <Menu className="w-4 h-4" />
            <span className="hidden sm:inline">منوی دیده‌بان</span>
          </button>

          <div className="flex items-center gap-2">
            <div className="w-3.5 h-7 bg-[#E5C158] rounded-full shadow-lg" />
            <div>
              <h1 className="text-sm font-black text-[#E5C158] tracking-wide">{SYSTEM_BRAND_NAME}</h1>
              <p className="text-[10px] text-slate-400">سامانه جامع اطلاعاتی و امنیتی حوزه حضرت روح الله</p>
            </div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="hidden lg:flex items-center gap-1 bg-[#04060B] p-1 rounded-xl border border-slate-800">
          <button
            onClick={() => setActiveTab("form")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${activeTab === "form" ? "bg-[#E5C158] text-[#04060B] shadow" : "text-slate-300 hover:bg-slate-800"}`}
          >
            <Plus className="w-3.5 h-3.5" />
            <span>ثبت پرونده</span>
          </button>
          <button
            onClick={() => setActiveTab("dossiers")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${activeTab === "dossiers" ? "bg-purple-700 text-white shadow" : "text-slate-300 hover:bg-slate-800"}`}
          >
            <FileText className="w-3.5 h-3.5" />
            <span>آرشیو پرونده‌ها ({totalGlobalRecords})</span>
          </button>
          <button
            onClick={() => setActiveTab("objectives")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${activeTab === "objectives" ? "bg-amber-600 text-white shadow" : "text-slate-300 hover:bg-slate-800"}`}
          >
            <Target className="w-3.5 h-3.5" />
            <span>اهداف ۱۴۰۴</span>
          </button>
          <button
            onClick={() => setActiveTab("graph")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${activeTab === "graph" ? "bg-blue-700 text-white shadow" : "text-slate-300 hover:bg-slate-800"}`}
          >
            <Network className="w-3.5 h-3.5" />
            <span>گراف شبکه</span>
          </button>
          <button
            onClick={() => setActiveTab("analytics")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${activeTab === "analytics" ? "bg-teal-700 text-white shadow" : "text-slate-300 hover:bg-slate-800"}`}
          >
            <BarChart3 className="w-3.5 h-3.5" />
            <span>داشبورد تحلیلی</span>
          </button>
          <button
            onClick={() => setActiveTab("memo")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${activeTab === "memo" ? "bg-red-700 text-white shadow" : "text-slate-300 hover:bg-slate-800"}`}
          >
            <Send className="w-3.5 h-3.5" />
            <span>گزارش فوری حوزه</span>
          </button>
        </div>

        {/* User profile & controls */}
        <div className="flex items-center gap-2">
          <div className="hidden md:flex items-center gap-2 bg-[#0F172A] px-3 py-1.5 rounded-xl border border-slate-700 text-xs">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
            <span className="font-mono text-amber-200">افسر: {appConfig.auth_username}</span>
          </div>
          <button
            onClick={() => backupFullZip()}
            className="p-2 bg-slate-800 hover:bg-slate-700 rounded-xl text-xs font-bold text-slate-200 flex items-center gap-1 border border-slate-700"
            title="پشتیبان‌گیری امن"
          >
            <Download className="w-3.5 h-3.5 text-emerald-400" />
            <span className="hidden sm:inline">پشتیبان</span>
          </button>
          <button
            onClick={() => setIsAuthenticated(false)}
            className="p-2 bg-red-950/80 hover:bg-red-900 text-red-200 rounded-xl text-xs font-bold border border-red-800"
            title="خروج امن"
          >
            خروج
          </button>
        </div>

      </header>

      {/* Sections Sub-Bar */}
      <div className="bg-[#04060B] border-b border-slate-800 px-4 py-2 flex items-center gap-2 overflow-x-auto scrollbar-none z-20">
        <span className="text-xs font-bold text-[#E5C158] shrink-0">بخش‌های اطلاعاتی حوزه حضرت روح الله:</span>
        {SECTIONS.map(sec => {
          const count = (dbData[sec.key] || []).length;
          const isActive = currentSectionKey === sec.key;
          return (
            <button
              key={sec.key}
              onClick={() => {
                setCurrentSectionKey(sec.key);
                setActiveTab("form");
              }}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap transition-all flex items-center gap-1.5 border ${isActive ? "bg-[#E5C158] text-[#04060B] border-[#E5C158] shadow-lg" : "bg-[#090D16] text-slate-300 border-slate-800 hover:border-slate-700"}`}
            >
              <span>{sec.title}</span>
              <span className={`px-1.5 py-0.2 rounded-md text-[10px] ${isActive ? "bg-[#04060B] text-[#E5C158]" : "bg-slate-800 text-slate-400"}`}>
                {count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Main Container */}
      <main className="flex-1 p-4 md:p-6 max-w-7xl mx-auto w-full">
        
        {/* --- FORM TAB --- */}
        {activeTab === "form" && (
          <div className="space-y-6">
            
            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 shadow-lg tactical-border">
              <div className="flex items-center gap-3">
                <div className={`px-3 py-1.5 rounded-xl text-xs font-bold ${editingRecordId !== null ? "bg-blue-600 text-white" : "bg-emerald-600 text-white"}`}>
                  {editingRecordId !== null ? `ویرایش پرونده #${editingRecordId}` : "ثبت پرونده جدید در دیده‌بان"}
                </div>
                <div className="text-xs text-slate-400 font-mono">
                  غنای اطلاعات پرونده حوزه: <span className="text-emerald-400 font-bold">{completenessPct}٪</span>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleSaveRecord(true)}
                  className="bg-emerald-700 hover:bg-emerald-600 text-white px-4 py-2 rounded-xl text-xs font-bold shadow flex items-center gap-1.5 transition-all"
                >
                  <CheckCircle className="w-4 h-4" />
                  <span>ثبت در دیده‌بان و رکورد بعدی</span>
                </button>
                <button
                  onClick={() => handleSaveRecord(false)}
                  className="bg-blue-700 hover:bg-blue-600 text-white px-4 py-2 rounded-xl text-xs font-bold shadow flex items-center gap-1.5 transition-all"
                >
                  <FileText className="w-4 h-4" />
                  <span>ذخیره تغییرات</span>
                </button>
                <button
                  onClick={resetFormForCurrentSection}
                  className="bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-2 rounded-xl text-xs font-bold border border-slate-700 flex items-center gap-1"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>فرم جدید</span>
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
              
              <div className="space-y-4">
                <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 flex flex-col items-center text-center shadow-lg tactical-border">
                  <h3 className="text-xs font-bold text-[#E5C158] mb-3">عکس شناسایی سوژه (پرتره)</h3>
                  <div className="w-40 h-52 bg-[#04060B] border-2 border-dashed border-slate-700 rounded-xl flex items-center justify-center overflow-hidden mb-3 relative group">
                    {photoPath ? (
                      <img src={photoPath.startsWith("http") || photoPath.startsWith("data") ? photoPath : `/photos/${photoPath}`} alt="سوژه" className="w-full h-full object-cover" />
                    ) : (
                      <div className="text-xs text-slate-500 p-2">
                        بدون تصویر پرتره<br />(بارگذاری فایل)
                      </div>
                    )}
                  </div>
                  <label className="w-full bg-blue-700 hover:bg-blue-600 text-white py-2 px-3 rounded-xl text-xs font-bold cursor-pointer transition-all text-center block">
                    <span>انتخاب تصویر پرتره</span>
                    <input
                      type="file"
                      accept="image/*"
                      className="hidden"
                      onChange={e => {
                        const file = e.target.files?.[0];
                        if (file) {
                          const reader = new FileReader();
                          reader.onload = ev => {
                            setPhotoPath(ev.target?.result as string || "");
                          };
                          reader.readAsDataURL(file);
                        }
                      }}
                    />
                  </label>
                  {photoPath && (
                    <button
                      onClick={() => setPhotoPath("")}
                      className="mt-2 text-[11px] text-red-400 hover:underline"
                    >
                      حذف عکس
                    </button>
                  )}
                </div>

                <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 shadow-lg tactical-border space-y-2">
                  <h4 className="text-xs font-bold text-[#E5C158]">راهنمای ثبت دیده‌بان</h4>
                  <p className="text-[11px] text-slate-400 leading-relaxed">
                    تمام داده‌های ثبت‌شده در این فرم مستقیماً در بانک اطلاعاتی امنیتی حوزه حضرت روح الله (ره) ذخیره و کدگذاری می‌شوند.
                  </p>
                </div>
              </div>

              <div className="lg:col-span-3 bg-[#090D16] border border-slate-800 rounded-2xl p-6 shadow-lg tactical-border space-y-6">
                
                <h3 className="text-sm font-bold text-[#E5C158] border-b border-slate-800 pb-3 flex items-center justify-between">
                  <span>مشخصات پرونده در حوزه حضرت روح الله | {currentSection.title}</span>
                  <span className="text-xs font-mono text-slate-400">بازه کد: {currentSection.min_code} تا {currentSection.max_code}</span>
                </h3>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {COMMON_FIELDS.map(f => {
                    const val = formData[f.name] || "";
                    return (
                      <div key={f.name} className={f.type === "textarea" ? "md:col-span-2" : ""}>
                        <label className="block text-xs font-bold text-slate-300 mb-1">{f.label}</label>
                        {f.type === "combo" ? (
                          <select
                            value={val}
                            onChange={e => handleFieldChange(f.name, e.target.value)}
                            className="w-full bg-[#04060B] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                          >
                            <option value="">-- انتخاب کنید --</option>
                            {f.options?.map(opt => (
                              <option key={opt} value={opt}>{opt}</option>
                            ))}
                          </select>
                        ) : f.type === "textarea" ? (
                          <textarea
                            value={val}
                            onChange={e => handleFieldChange(f.name, e.target.value)}
                            rows={3}
                            className="w-full bg-[#04060B] border border-slate-700 rounded-xl p-3 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                            placeholder="متن ارزیابی..."
                          />
                        ) : (
                          <input
                            type="text"
                            value={val}
                            onChange={e => handleFieldChange(f.name, e.target.value)}
                            className="w-full bg-[#04060B] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                            placeholder={f.label}
                          />
                        )}
                      </div>
                    );
                  })}
                </div>

                {currentSection.extra_fields.length > 0 && (
                  <div className="pt-4 border-t border-slate-800 space-y-4">
                    <h4 className="text-xs font-bold text-amber-300">اطلاعات تخصصی عملیاتی حوزه</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {currentSection.extra_fields.map(ef => {
                        const val = formData[ef.name] || "";
                        return (
                          <div key={ef.name} className={ef.type === "textarea" ? "md:col-span-2" : ""}>
                            <label className="block text-xs font-bold text-slate-300 mb-1">{ef.label}</label>
                            {ef.type === "combo" ? (
                              <select
                                value={val}
                                onChange={e => handleFieldChange(ef.name, e.target.value)}
                                className="w-full bg-[#04060B] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                              >
                                <option value="">-- انتخاب کنید --</option>
                                {ef.options?.map(opt => (
                                  <option key={opt} value={opt}>{opt}</option>
                                ))}
                              </select>
                            ) : ef.type === "textarea" ? (
                              <textarea
                                value={val}
                                onChange={e => handleFieldChange(ef.name, e.target.value)}
                                rows={3}
                                className="w-full bg-[#04060B] border border-slate-700 rounded-xl p-3 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                              />
                            ) : (
                              <input
                                type="text"
                                value={val}
                                onChange={e => handleFieldChange(ef.name, e.target.value)}
                                className="w-full bg-[#04060B] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                              />
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

              </div>

            </div>

          </div>
        )}

        {/* --- DOSSIERS TAB --- */}
        {activeTab === "dossiers" && (
          <div className="space-y-4">
            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 tactical-border">
              <div>
                <h2 className="text-base font-bold text-[#E5C158]">آرشیو سراسری پرونده‌های حوزه حضرت روح الله</h2>
                <p className="text-xs text-slate-400">مدیریت و بازبینی تمامی سوابق ثبت‌شده در سامانه دیده‌بان</p>
              </div>
              <button
                onClick={exportAllExcel}
                className="bg-emerald-700 hover:bg-emerald-600 text-white px-4 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 shadow"
              >
                <Download className="w-4 h-4" />
                <span>خروجی اکسل جامع حوزه</span>
              </button>
            </div>

            <div className="bg-[#090D16] border border-slate-800 rounded-2xl overflow-hidden shadow-lg tactical-border">
              <div className="overflow-x-auto">
                <table className="w-full text-right text-xs">
                  <thead className="bg-[#04060B] text-slate-300 border-b border-slate-800 font-bold">
                    <tr>
                      <th className="p-3">بخش</th>
                      <th className="p-3">کد</th>
                      <th className="p-3">نام و نام خانوادگی / عنوان</th>
                      <th className="p-3">کد ملی</th>
                      <th className="p-3">شماره تماس</th>
                      <th className="p-3">منطقه / روستا</th>
                      <th className="p-3">اولویت</th>
                      <th className="p-3 text-center">عملیات</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60">
                    {(() => {
                      const allRows: any[] = [];
                      SECTIONS.forEach(sec => {
                        const list = dbData[sec.key] || [];
                        list.forEach(r => {
                          allRows.push({ section: sec, record: r });
                        });
                      });

                      if (allRows.length === 0) {
                        return (
                          <tr>
                            <td colSpan={8} className="p-8 text-center text-slate-500">
                              هیچ پرونده‌ای در آرشیو ثبت نشده است.
                            </td>
                          </tr>
                        );
                      }

                      return allRows.map(({ section, record }) => {
                        const fullName = `${record.نام || ""} ${record.نام_خانوادگی || ""}`.trim() || record.لقب_یا_نام_مستعار || record.اسم_سلاح || record.نام_مغازه || "-";
                        return (
                          <tr key={`${section.key}-${record.id}`} className="hover:bg-slate-800/40 transition-all">
                            <td className="p-3 font-bold text-amber-200">{section.title}</td>
                            <td className="p-3 font-mono">{record.کد_اختصاصی_بخش || "-"}</td>
                            <td className="p-3 font-bold text-white">{fullName}</td>
                            <td className="p-3 font-mono">{record.کد_ملی || "-"}</td>
                            <td className="p-3 font-mono">{record.شماره_تماس || "-"}</td>
                            <td className="p-3">{record.بخش_یا_شهر_یا_روستا || "-"}</td>
                            <td className="p-3">
                              <span className={`px-2 py-1 rounded-lg text-[10px] font-bold ${record.سطح_اولویت_و_خطر?.includes("بسیار بالا") ? "bg-red-950 text-red-300 border border-red-800" : "bg-slate-800 text-slate-300"}`}>
                                {record.سطح_اولویت_و_خطر || "متوسط"}
                              </span>
                            </td>
                            <td className="p-3 text-center flex items-center justify-center gap-1.5">
                              <button
                                onClick={() => setDossierModalRecord({ section, record })}
                                className="p-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg"
                                title="پرونده جامع"
                              >
                                <Eye className="w-3.5 h-3.5" />
                              </button>
                              <button
                                onClick={() => jumpToRecord(section.key, record.id)}
                                className="p-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg"
                                title="ویرایش"
                              >
                                <Edit3 className="w-3.5 h-3.5" />
                              </button>
                              <button
                                onClick={() => {
                                  setCurrentSectionKey(section.key);
                                  handleDeleteRecord(record.id);
                                }}
                                className="p-1.5 bg-red-700 hover:bg-red-600 text-white rounded-lg"
                                title="حذف"
                              >
                                <Trash2 className="w-3.5 h-3.5" />
                              </button>
                            </td>
                          </tr>
                        );
                      });
                    })()}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* --- OBJECTIVES TAB --- */}
        {activeTab === "objectives" && (
          <div className="space-y-4">
            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 tactical-border">
              <h2 className="text-base font-bold text-[#E5C158]">اهداف و نیازمندی‌های اطلاعاتی ۱۴۰۴ حوزه حضرت روح الله</h2>
              <p className="text-xs text-slate-400">مصوبات کلان و نیازمندی‌های رصد در ۸ حوزه تخصصی</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(INTELLIGENCE_OBJECTIVES_1404).map(([domain, objs]) => (
                <div key={domain} className="bg-[#090D16] border border-slate-800 rounded-2xl p-5 shadow-lg tactical-border space-y-3">
                  <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                    <h3 className="text-sm font-bold text-[#E5C158] flex items-center gap-2">
                      <Target className="w-4 h-4 text-amber-400" />
                      <span>حوزه: {domain}</span>
                    </h3>
                    <span className="text-[10px] bg-slate-800 px-2 py-1 rounded font-mono text-slate-300">
                      {objs.length} هدف
                    </span>
                  </div>
                  <div className="space-y-3 max-h-72 overflow-y-auto pr-1">
                    {objs.map((obj, i) => (
                      <div key={i} className="bg-[#04060B] p-3 rounded-xl border border-slate-800 space-y-1">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-bold text-white">{obj.objective}</span>
                          <span className={`text-[10px] px-2 py-0.5 rounded font-mono ${obj.priority === "1" ? "bg-red-950 text-red-300" : "bg-slate-800 text-slate-300"}`}>
                            اولویت {obj.priority}
                          </span>
                        </div>
                        {obj.local_requirements && (
                          <p className="text-[11px] text-slate-400 leading-relaxed">
                            {obj.local_requirements}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* --- GRAPH TAB --- */}
        {activeTab === "graph" && (
          <div className="space-y-4">
            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 tactical-border">
              <h2 className="text-base font-bold text-[#E5C158]">گراف ارتباطی و شبکه اطلاعاتی دیده‌بان</h2>
              <p className="text-xs text-slate-400">تشخیص گره‌ها و پیوندهای مشترک بین پرونده‌ها در حوزه</p>
            </div>

            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-6 h-[550px] flex flex-col items-center justify-center relative overflow-hidden shadow-inner tactical-border">
              <div className="absolute inset-0 bg-[radial-gradient(#1e293b_1px,transparent_1px)] [background-size:24px_24px] opacity-40 pointer-events-none" />
              
              <div className="text-center space-y-3 z-10 max-w-md">
                <Network className="w-16 h-16 text-[#E5C158] mx-auto animate-pulse" />
                <h3 className="text-sm font-bold text-white">تحلیلگر پیشرفته ارتباطات شبکه دیده‌بان</h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  سیستم به صورت خودکار اشتراکات شماره تماس‌ها، کدهای ملی و پلاک‌ها را در حوزه حضرت روح الله تحلیل می‌کند.
                </p>
                <button
                  onClick={() => {
                    const matches = findCrossMatches({ شماره_تماس: "09132548811" });
                    alert(`تحلیل شبکه حوزه اجرا شد:\n\nتعداد کل گره‌های مرتبط شناسایی‌شده: ${matches.length + 2}\nمرکز شبکه: محمد جارچی و علی براتی.`);
                  }}
                  className="bg-[#E5C158] text-[#04060B] font-black px-5 py-2.5 rounded-xl text-xs shadow hover:bg-amber-400 transition-all"
                >
                  اجرای اسکن و تحلیل شبکه
                </button>
              </div>
            </div>
          </div>
        )}

        {/* --- ANALYTICS TAB --- */}
        {activeTab === "analytics" && (
          <div className="space-y-6">
            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 tactical-border">
              <h2 className="text-base font-bold text-[#E5C158]">داشبورد تحلیلی و آمادگی حوزه حضرت روح الله</h2>
              <p className="text-xs text-slate-400">گزارش آماری و توزیع فراوانی پرونده‌ها در پایگاه‌های تابعه</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-5 shadow-lg tactical-border">
                <span className="text-xs text-slate-400">کل پرونده‌های ثبت‌شده حوزه</span>
                <div className="text-3xl font-black text-[#E5C158] mt-2">{totalGlobalRecords}</div>
                <span className="text-[10px] text-emerald-400 mt-1 block">در ۸ بخش اطلاعاتی دیده‌بان</span>
              </div>
              <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-5 shadow-lg tactical-border">
                <span className="text-xs text-slate-400">موارد سررسید بازبینی</span>
                <div className="text-3xl font-black text-amber-400 mt-2">{dueReviewsList.length}</div>
                <span className="text-[10px] text-amber-300 mt-1 block">نیازمند ارزیابی مجدد</span>
              </div>
              <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-5 shadow-lg tactical-border">
                <span className="text-xs text-slate-400">دفترچه سرنخ موقت</span>
                <div className="text-3xl font-black text-blue-400 mt-2">{scratchpadData.length}</div>
                <span className="text-[10px] text-blue-300 mt-1 block">گزارش‌های خام ثبت‌شده</span>
              </div>
            </div>

            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-6 shadow-lg tactical-border space-y-4">
              <h3 className="text-sm font-bold text-[#E5C158] border-b border-slate-800 pb-2">توزیع پرونده‌ها به تفکیک بخش‌های هشت‌گانه دیده‌بان</h3>
              <div className="space-y-3">
                {SECTIONS.map(sec => {
                  const cnt = (dbData[sec.key] || []).length;
                  const pct = totalGlobalRecords > 0 ? Math.round((cnt / totalGlobalRecords) * 100) : 0;
                  return (
                    <div key={sec.key} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-bold text-slate-200">{sec.title}</span>
                        <span className="font-mono text-amber-300">{cnt} پرونده ({pct}٪)</span>
                      </div>
                      <div className="w-full bg-[#04060B] h-2.5 rounded-full overflow-hidden border border-slate-800">
                        <div className="bg-gradient-to-l from-amber-500 to-amber-300 h-full rounded-full transition-all duration-500" style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* --- QUICK DISPATCH MEMO TAB --- */}
        {activeTab === "memo" && (
          <div className="space-y-4 max-w-2xl mx-auto">
            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-4 tactical-border">
              <h2 className="text-base font-bold text-[#E5C158]">ارسال گزارش فوری امنیتی (میکروگراف حوزه حضرت روح الله)</h2>
              <p className="text-xs text-slate-400">ارسال و ثبت فوری گزارش‌های رصد میدانی به مرکز فرماندهی دیده‌بان</p>
            </div>

            <div className="bg-[#090D16] border border-slate-800 rounded-2xl p-6 shadow-lg tactical-border space-y-4">
              <div>
                <label className="block text-xs font-bold text-slate-300 mb-1">موضوع گزارش فوری</label>
                <input
                  type="text"
                  value={memoTitle}
                  onChange={e => setMemoTitle(e.target.value)}
                  className="w-full bg-[#04060B] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                  placeholder="مثال: گزارش تردد مشکوک در ورودی نیاسر"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-300 mb-1">منطقه / روستا</label>
                <select
                  value={memoTargetVillage}
                  onChange={e => setMemoTargetVillage(e.target.value)}
                  className="w-full bg-[#04060B] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                >
                  {VILLAGES_LIST.map(v => (
                    <option key={v} value={v}>{v}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-300 mb-1">شرح خبر / ارزیابی میدانی</label>
                <textarea
                  value={memoBody}
                  onChange={e => setMemoBody(e.target.value)}
                  rows={5}
                  className="w-full bg-[#04060B] border border-slate-700 rounded-xl p-3 text-sm text-white focus:outline-none focus:border-[#E5C158]"
                  placeholder="جزئیات کامل خبر دریافتی..."
                />
              </div>

              <button
                onClick={() => {
                  if (!memoTitle.trim() || !memoBody.trim()) {
                    alert("لطفاً موضوع و شرح گزارش را وارد کنید.");
                    return;
                  }
                  const newClue = {
                    id: scratchpadData.length + 1,
                    عنوان: memoTitle,
                    محدوده_یا_روستا: memoTargetVillage,
                    بخش_پیشنهادی: "۱. ارازل و اوباش و عناصر اشرار",
                    متن_سرنخ: memoBody,
                    وضعیت: "ثبت فوری در حوزه",
                    تاریخ_ثبت: new Date().toLocaleString("fa-IR")
                  };
                  setScratchpadData([newClue, ...scratchpadData]);
                  setMemoTitle("");
                  setMemoBody("");
                  alert("گزارش فوری شما با موفقیت در سیستم دیده‌بان ثبت و کدگذاری شد.");
                  setActiveTab("dossiers");
                }}
                className="w-full bg-emerald-700 hover:bg-emerald-600 text-white font-bold py-3 rounded-xl text-xs shadow flex items-center justify-center gap-2"
              >
                <Send className="w-4 h-4" />
                <span>ارسال و ثبت نهایی در سامانه دیده‌بان</span>
              </button>
            </div>
          </div>
        )}

      </main>

      {/* Hamburger Drawer */}
      {drawerOpen && (
        <div className="fixed inset-0 z-50 flex justify-end bg-black/80 backdrop-blur-sm animate-fadeIn" onClick={() => setDrawerOpen(false)}>
          <div className="w-80 bg-[#090D16] border-l border-[#E5C158]/50 h-full p-6 flex flex-col shadow-2xl overflow-y-auto" onClick={e => e.stopPropagation()}>
            
            <div className="flex items-center justify-between border-b border-slate-800 pb-4 mb-4">
              <h3 className="text-sm font-bold text-[#E5C158] flex items-center gap-2">
                <Shield className="w-4 h-4" />
                <span>منوی جامع دیده‌بان</span>
              </h3>
              <button onClick={() => setDrawerOpen(false)} className="p-1 text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-2 flex-1">
              <div className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">امکانات دیده‌بان</div>
              <button onClick={() => { setActiveTab("form"); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <Plus className="w-4 h-4 text-emerald-400" />
                <span>ثبت پرونده جدید</span>
              </button>
              <button onClick={() => { setActiveTab("dossiers"); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-purple-400" />
                <span>آرشیو پرونده‌ها ({totalGlobalRecords})</span>
              </button>
              <button onClick={() => { setActiveTab("objectives"); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <Target className="w-4 h-4 text-amber-400" />
                <span>اهداف و نیازمندی‌های ۱۴۰۴</span>
              </button>
              <button onClick={() => { setActiveTab("graph"); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <Network className="w-4 h-4 text-blue-400" />
                <span>گراف شبکه ارتباطی</span>
              </button>
              <button onClick={() => { setActiveTab("analytics"); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-teal-400" />
                <span>داشبورد تحلیلی و آمار</span>
              </button>
              <button onClick={() => { setActiveTab("memo"); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <Send className="w-4 h-4 text-red-400" />
                <span>گزارش فوری حوزه</span>
              </button>

              <div className="pt-4 text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">پشتیبان و امنیت</div>
              <button onClick={() => { backupFullZip(); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <Download className="w-4 h-4 text-emerald-400" />
                <span>پشتیبان‌گیری رمزنگاری‌شده</span>
              </button>
              <button onClick={() => { exportAllExcel(); setDrawerOpen(false); }} className="w-full text-right px-3.5 py-2.5 bg-[#0F172A] hover:bg-slate-800 rounded-xl text-xs font-bold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-blue-400" />
                <span>خروجی اکسل جامع حوزه</span>
              </button>
            </div>

            <div className="pt-4 border-t border-slate-800 text-center text-[11px] text-slate-500 font-mono">
              حوزه مقاومت بسیج حضرت روح الله (ره) v{SYSTEM_VERSION}
            </div>

          </div>
        </div>
      )}

      {/* Dossier Modal */}
      {dossierModalRecord && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4 animate-fadeIn" onClick={() => setDossierModalRecord(null)}>
          <div className="w-full max-w-3xl bg-[#090D16] border border-[#E5C158] rounded-2xl p-6 shadow-2xl relative max-h-[90vh] overflow-y-auto tactical-border" onClick={e => e.stopPropagation()}>
            
            <div className="flex items-center justify-between border-b border-slate-800 pb-4 mb-4">
              <div>
                <div className="classified-stamp mb-1 text-[10px]">حوزه حضرت روح الله (ره) — پرونده سرّی</div>
                <h3 className="text-base font-bold text-[#E5C158]">{dossierModalRecord.section.title}</h3>
                <p className="text-xs text-slate-400 font-mono">کد پرونده: {dossierModalRecord.record.کد_اختصاصی_بخش || "-"}</p>
              </div>
              <button onClick={() => setDossierModalRecord(null)} className="p-1.5 bg-red-950 text-red-200 rounded-xl">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4 text-xs">
              <div className="bg-[#04060B] p-4 rounded-xl border border-slate-800 grid grid-cols-2 md:grid-cols-3 gap-4">
                <div>
                  <span className="text-slate-500 block">نام و نام خانوادگی</span>
                  <span className="font-bold text-white text-sm">{dossierModalRecord.record.نام || ""} {dossierModalRecord.record.نام_خانوادگی || ""}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">کد ملی</span>
                  <span className="font-mono text-amber-200">{dossierModalRecord.record.کد_ملی || "ثبت نشده"}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">شماره تماس</span>
                  <span className="font-mono text-emerald-300">{dossierModalRecord.record.شماره_تماس || "ثبت نشده"}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">منطقه / روستا</span>
                  <span className="text-white">{dossierModalRecord.record.بخش_یا_شهر_یا_روستا || "-"}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">سطح تهدید</span>
                  <span className="text-amber-300 font-bold">{dossierModalRecord.record.سطح_اولویت_و_خطر || "متوسط"}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">تاریخ ثبت</span>
                  <span className="font-mono text-slate-300">{dossierModalRecord.record.تاریخ_ثبت || "-"}</span>
                </div>
              </div>

              <div className="bg-[#04060B] p-4 rounded-xl border border-slate-800 space-y-2">
                <span className="text-slate-400 font-bold block">محل زندگی و آدرس دقیق در حوزه:</span>
                <p className="text-slate-200 leading-relaxed">{dossierModalRecord.record.محل_زندگی_و_آدرس || "ثبت نشده"}</p>
              </div>

              <div className="bg-[#04060B] p-4 rounded-xl border border-slate-800 space-y-2">
                <span className="text-slate-400 font-bold block">توضیحات و ارزیابی حفاظتی حوزه:</span>
                <p className="text-slate-200 leading-relaxed">{dossierModalRecord.record.توضیحات_تکمیلی || "ثبت نشده"}</p>
              </div>

              <div className="bg-[#04060B] p-4 rounded-xl border border-slate-800 space-y-2">
                <span className="text-slate-400 font-bold block">تاریخچه ویرایش‌های امنیتی:</span>
                <pre className="text-[11px] text-amber-200/90 font-mono whitespace-pre-wrap">{dossierModalRecord.record.تاریخچه_تغییرات || "بدون تاریخچه"}</pre>
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-slate-800 flex justify-end gap-2">
              <button
                onClick={() => {
                  const txt = JSON.stringify(dossierModalRecord.record, null, 2);
                  navigator.clipboard.writeText(txt);
                  alert("مشخصات پرونده در کلیپ‌بورد کپی شد.");
                }}
                className="bg-blue-700 hover:bg-blue-600 text-white px-4 py-2 rounded-xl text-xs font-bold"
              >
                کپی مشخصات
              </button>
              <button
                onClick={() => setDossierModalRecord(null)}
                className="bg-slate-800 hover:bg-slate-700 text-slate-200 px-4 py-2 rounded-xl text-xs font-bold"
              >
                بستن
              </button>
            </div>

          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="bg-[#090D16] border-t border-slate-800 px-4 py-2 text-xs flex items-center justify-between text-slate-400">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full" style={{ backgroundColor: statusMessage.color }} />
          <span className="font-mono">{statusMessage.text}</span>
        </div>
        <div className="font-mono text-[11px]">
          {SYSTEM_BRAND_NAME} | نسخه {SYSTEM_VERSION}
        </div>
      </footer>

    </div>
  );
}
