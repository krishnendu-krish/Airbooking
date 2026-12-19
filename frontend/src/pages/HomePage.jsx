import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowRight, ArrowUpRight, BadgeCheck, Globe2, HeartHandshake, Luggage, ShieldCheck, Sparkles, Star, TicketCheck } from 'lucide-react'
import { FlightSearchForm } from '../components/UI'
import { localDateInput } from '../utils/format'

export default function HomePage() {
  const navigate = useNavigate()
  const [values, setValues] = useState({ departure_airport: '', arrival_airport: '', date: localDateInput(7), passengers: '1' })
  const update = (key, value) => setValues((current) => ({ ...current, [key]: value }))
  const submit = (event) => { event.preventDefault(); navigate(`/flights/search?departure_airport=${encodeURIComponent(values.departure_airport)}&arrival_airport=${encodeURIComponent(values.arrival_airport)}&date=${values.date}&passengers=${values.passengers}`) }
  return <>
    <section className="hero-section"><div className="hero-wash" /><div className="hero-content"><div className="hero-copy"><div className="hero-kicker"><Sparkles size={15} /> YOUR NEXT CHAPTER STARTS HERE</div><h1>Somewhere<br />wonderful is<br /><span>closer than you think.</span></h1><p>Find the right flight, take the scenic route, and make more room for the moments that stay with you.</p><div className="hero-trust"><span><ShieldCheck size={16} /> Secure booking</span><span><BadgeCheck size={16} /> Thoughtfully simple</span></div></div><div className="hero-art" aria-label="Illustration of a flight connecting destinations"><div className="sun-halo" /><div className="route-arc" /><span className="route-pin pin-left"><i /><b>DEL</b></span><span className="route-pin pin-right"><i /><b>GOA</b></span><span className="hero-plane"><ArrowRight size={38} /></span><div className="floating-note"><span className="note-icon"><Luggage size={17} /></span><span><b>Your next story</b><small>Just one flight away</small></span><Star size={15} fill="currentColor" /></div><span className="art-spark spark-one">✳</span><span className="art-spark spark-two">✦</span><div className="hero-orbit" /></div></div>
      <div className="booking-search-wrap"><div className="search-caption"><span>✦ &nbsp; WHERE TO NEXT?</span><span>One way to a better getaway</span></div><FlightSearchForm values={values} onChange={update} onSubmit={submit} /></div>
    </section>
    <section className="home-benefits"><div className="section-heading"><div className="eyebrow">THE AIRBOOKING DIFFERENCE</div><h2>Travel, with the details taken care of.</h2><p>Everything you need to go from “what if?” to “we’re here.”</p></div><div className="benefit-grid"><article><span className="benefit-icon icon-blue"><Globe2 /></span><h3>Find your way</h3><p>Search real flights by route and date. Your options come straight from our flight partners.</p></article><article><span className="benefit-icon icon-lilac"><HeartHandshake /></span><h3>Booking made human</h3><p>A clear checkout, a confirmation you can trust, and every trip in one tidy place.</p></article><article><span className="benefit-icon icon-mint"><TicketCheck /></span><h3>Ready when you are</h3><p>Save your booking details and check the latest flight status before you head out.</p></article></div></section>
    <section className="home-cta"><div><span className="eyebrow">A LITTLE FURTHER, A LITTLE CLOSER</span><h2>Make space for your next somewhere.</h2></div><button className="button button-white" onClick={() => document.querySelector('.booking-search-wrap')?.scrollIntoView({ behavior: 'smooth', block: 'center' })}>Find a flight <ArrowUpRight size={17} /></button><span className="cta-stamp"><span>AB</span>GO<br />WANDER</span></section>
  </>
}
